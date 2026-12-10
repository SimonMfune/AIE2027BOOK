"""Delete everything Chapter 7 and Lab 7 created in AWS (resources tagged
project=aie-ch07, or named after it). Run: python labs/lab07/teardown.py
It asks before deleting, and is safe to run twice."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch07"))
import aws_basics as aws  # noqa: E402

FAMILIES = ["income-api", "lab07"]


def step(label, action):
    try:
        action()
        print(f"deleted  {label}")
    except Exception as error:  # carry on: one failure should not block the rest
        reason = getattr(error, "response", {}).get("Error", {}).get("Code", error)
        print(f"skipped  {label} ({reason})")


def services_and_cluster():
    ecs = aws.client("ecs")
    found = ecs.list_services(cluster=aws.PROJECT)["serviceArns"]
    for arn in found:
        ecs.delete_service(cluster=aws.PROJECT, service=arn, force=True)
    if found:
        ecs.get_waiter("services_inactive").wait(cluster=aws.PROJECT, services=found)
    for family in FAMILIES:
        for status in ("ACTIVE", "INACTIVE"):
            arns = ecs.list_task_definitions(familyPrefix=family,
                                             status=status)["taskDefinitionArns"]
            for arn in arns:
                if status == "ACTIVE":
                    ecs.deregister_task_definition(taskDefinition=arn)
            if arns:
                for start in range(0, len(arns), 10):  # the API takes 10 at a time
                    ecs.delete_task_definitions(taskDefinitions=arns[start:start + 10])
    ecs.delete_cluster(cluster=aws.PROJECT)


def repositories():
    ecr = aws.client("ecr")
    for repo in ecr.describe_repositories()["repositories"]:
        if repo["repositoryName"].startswith(f"{aws.PROJECT}/"):
            ecr.delete_repository(repositoryName=repo["repositoryName"], force=True)


def parameters():
    ssm = aws.client("ssm")
    found = ssm.get_parameters_by_path(Path=f"/{aws.PROJECT}/")["Parameters"]
    if found:
        ssm.delete_parameters(Names=[p["Name"] for p in found])


def security_group():
    ec2 = aws.client("ec2")
    groups = ec2.describe_security_groups(Filters=[
        {"Name": "group-name", "Values": [aws.PROJECT]}])["SecurityGroups"]
    for group in groups:
        for _ in range(12):  # network interfaces can take a minute to be released
            try:
                ec2.delete_security_group(GroupId=group["GroupId"])
                break
            except ec2.exceptions.ClientError:
                time.sleep(10)
        else:
            raise RuntimeError("still in use; run teardown again in a few minutes")


def role(name):
    iam = aws.client("iam")
    for policy in iam.list_role_policies(RoleName=name)["PolicyNames"]:
        iam.delete_role_policy(RoleName=name, PolicyName=policy)
    for policy in iam.list_attached_role_policies(RoleName=name)["AttachedPolicies"]:
        iam.detach_role_policy(RoleName=name, PolicyArn=policy["PolicyArn"])
    iam.delete_role(RoleName=name)


def budget():
    account = aws.client("sts").get_caller_identity()["Account"]
    aws.boto3.client("budgets", region_name="us-east-1").delete_budget(
        AccountId=account, BudgetName=f"{aws.PROJECT}-monthly")


if __name__ == "__main__":
    if "--yes" not in sys.argv and input(
            f"Delete all {aws.PROJECT} resources in {aws.REGION}? Type yes: ") != "yes":
        sys.exit("Nothing deleted.")
    step("ECS services, task definitions and cluster", services_and_cluster)
    step("ECR repositories and images", repositories)
    step("SSM secrets", parameters)
    step("log group", lambda: aws.client("logs").delete_log_group(
        logGroupName=aws.LOG_GROUP))
    step("security group", security_group)
    step("execution role", lambda: role(aws.EXECUTION_ROLE))
    step("GitHub deploy role", lambda: role(f"{aws.PROJECT}-github-deploy"))
    step("monthly budget", budget)
    print("The GitHub OIDC provider is left in place, as other projects may use it.")
