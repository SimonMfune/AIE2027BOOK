"""Small AWS helpers used by Listings 7.6 and 7.7 and by Lab 7.

Every resource gets the tag project=aie-ch07, so labs/lab07/teardown.py can find
and delete everything this chapter creates. Region: AWS_REGION, default af-south-1
(Cape Town), which must be enabled in your account before first use.
"""
import json
import os
import urllib.request

from pathlib import Path

import boto3

try:  # read AWS_REGION and other settings from .env, if python-dotenv is installed
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except ImportError:
    pass

REGION = os.getenv("AWS_REGION", "af-south-1")
PROJECT = "aie-ch07"
TAGS = [{"key": "project", "value": PROJECT}]  # ECS spelling
TAGS_IAM = [{"Key": "project", "Value": PROJECT}]  # IAM, EC2 and ECR spelling
EXECUTION_ROLE = f"{PROJECT}-execution"
LOG_GROUP = f"/ecs/{PROJECT}"


def client(name):
    return boto3.client(name, region_name=REGION)


def execution_role(secret_arns=()):
    """The role ECS uses to pull images, write logs and read the named secrets."""
    iam = client("iam")
    trust = {"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow", "Action": "sts:AssumeRole",
        "Principal": {"Service": "ecs-tasks.amazonaws.com"}}]}
    try:
        role = iam.get_role(RoleName=EXECUTION_ROLE)["Role"]
    except iam.exceptions.NoSuchEntityException:
        role = iam.create_role(RoleName=EXECUTION_ROLE, Tags=TAGS_IAM,
                               AssumeRolePolicyDocument=json.dumps(trust))["Role"]
        iam.attach_role_policy(
            RoleName=EXECUTION_ROLE, PolicyArn="arn:aws:iam::aws:policy/service-role/"
            "AmazonECSTaskExecutionRolePolicy")
    if secret_arns:  # least privilege: these parameters and nothing else
        policy = {"Version": "2012-10-17", "Statement": [{
            "Effect": "Allow", "Action": "ssm:GetParameters",
            "Resource": list(secret_arns)}]}
        iam.put_role_policy(RoleName=EXECUTION_ROLE, PolicyName="read-secrets",
                            PolicyDocument=json.dumps(policy))
    return role["Arn"]


def put_secret(name, value):
    """Store a secret as an encrypted SSM parameter and return its ARN."""
    ssm = client("ssm")
    ssm.put_parameter(Name=name, Value=value, Type="SecureString", Overwrite=True)
    ssm.add_tags_to_resource(ResourceType="Parameter", ResourceId=name,
                             Tags=[{"Key": "project", "Value": PROJECT}])
    return ssm.get_parameter(Name=name)["Parameter"]["ARN"]


def log_group():
    logs = client("logs")
    try:
        logs.create_log_group(logGroupName=LOG_GROUP, tags={"project": PROJECT})
        logs.put_retention_policy(logGroupName=LOG_GROUP, retentionInDays=14)
    except logs.exceptions.ResourceAlreadyExistsException:
        pass
    return LOG_GROUP


def ecs_service_role():
    """ECS needs a service-linked role in each account. It is usually created with
    the first cluster, but not always in a new account, so make sure it exists."""
    iam = client("iam")
    try:
        iam.get_role(RoleName="AWSServiceRoleForECS")
    except iam.exceptions.NoSuchEntityException:
        iam.create_service_linked_role(AWSServiceName="ecs.amazonaws.com")


def cluster():
    ecs_service_role()
    ecs = client("ecs")
    return ecs.create_cluster(clusterName=PROJECT, tags=TAGS)["cluster"]["clusterArn"]


def my_cidr():
    """Your public IP as a /32 range, so only you can reach the service."""
    if os.getenv("ALLOWED_CIDR"):
        return os.environ["ALLOWED_CIDR"]
    with urllib.request.urlopen("https://checkip.amazonaws.com", timeout=10) as r:
        return r.read().decode().strip() + "/32"


def network(port):
    """Public subnets of the default VPC and a security group open only to you."""
    ec2 = client("ec2")
    vpc = ec2.describe_vpcs(Filters=[{"Name": "isDefault", "Values": ["true"]}])
    vpc_id = vpc["Vpcs"][0]["VpcId"]
    subnets = ec2.describe_subnets(Filters=[{"Name": "vpc-id", "Values": [vpc_id]}])
    found = ec2.describe_security_groups(Filters=[
        {"Name": "group-name", "Values": [PROJECT]},
        {"Name": "vpc-id", "Values": [vpc_id]}])["SecurityGroups"]
    if found:
        group_id = found[0]["GroupId"]
    else:
        group_id = ec2.create_security_group(
            GroupName=PROJECT, Description="Chapter 7 services", VpcId=vpc_id,
            TagSpecifications=[{"ResourceType": "security-group",
                                "Tags": TAGS_IAM}])["GroupId"]
        ec2.authorize_security_group_ingress(
            GroupId=group_id, IpPermissions=[{
                "IpProtocol": "tcp", "FromPort": port, "ToPort": port,
                "IpRanges": [{"CidrIp": my_cidr()}]}])
    return [s["SubnetId"] for s in subnets["Subnets"]], group_id


def public_ip(cluster_arn, service_name):
    """The public IP of the service's running task, or None if none is running."""
    ecs, ec2 = client("ecs"), client("ec2")
    tasks = ecs.list_tasks(cluster=cluster_arn, serviceName=service_name,
                           desiredStatus="RUNNING")["taskArns"]
    if not tasks:
        return None
    task = ecs.describe_tasks(cluster=cluster_arn, tasks=tasks[:1])["tasks"][0]
    details = task["attachments"][0]["details"]
    eni = next(d["value"] for d in details if d["name"] == "networkInterfaceId")
    nic = ec2.describe_network_interfaces(NetworkInterfaceIds=[eni])
    return nic["NetworkInterfaces"][0].get("Association", {}).get("PublicIp")


def budget(limit_usd, email):
    """A monthly cost budget that emails you at 50% and 100% of the limit."""
    account = client("sts").get_caller_identity()["Account"]
    alerts = [{"Notification": {"NotificationType": "ACTUAL",
                                "ComparisonOperator": "GREATER_THAN",
                                "Threshold": share, "ThresholdType": "PERCENTAGE"},
               "Subscribers": [{"SubscriptionType": "EMAIL", "Address": email}]}
              for share in (50.0, 100.0)]
    boto3.client("budgets", region_name="us-east-1").create_budget(  # global service
        AccountId=account,
        Budget={"BudgetName": f"{PROJECT}-monthly", "BudgetType": "COST",
                "TimeUnit": "MONTHLY",
                "BudgetLimit": {"Amount": str(limit_usd), "Unit": "USD"}},
        NotificationsWithSubscribers=alerts)
