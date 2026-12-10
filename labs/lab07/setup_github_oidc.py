"""Let one GitHub repository deploy Lab 7 with short-lived credentials (OIDC).

Run once, with your own AWS credentials:
    python labs/lab07/setup_github_oidc.py OWNER/REPO
Then, in the repository on GitHub, add a variable (Settings > Secrets and variables >
Actions > Variables) named AWS_ROLE_ARN with the ARN this script prints. No AWS key
is stored in GitHub.
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, __file__.rsplit("labs", 1)[0] + "ch07")
import aws_basics as aws  # noqa: E402

ISSUER = "token.actions.githubusercontent.com"
ROLE = f"{aws.PROJECT}-github-deploy"


def repo_ids(full_name):
    """GitHub's numeric owner and repository IDs. A private repository needs a
    token with read access in the GITHUB_TOKEN environment variable."""
    request = urllib.request.Request(f"https://api.github.com/repos/{full_name}")
    if os.getenv("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(request, timeout=10) as r:
        data = json.load(r)
    return data["owner"]["id"], data["id"]


def main(full_name):
    iam, account = aws.client("iam"), aws.client("sts").get_caller_identity()["Account"]
    provider = f"arn:aws:iam::{account}:oidc-provider/{ISSUER}"
    try:
        iam.get_open_id_connect_provider(OpenIDConnectProviderArn=provider)
    except iam.exceptions.NoSuchEntityException:
        iam.create_open_id_connect_provider(Url=f"https://{ISSUER}",
                                            ClientIDList=["sts.amazonaws.com"],
                                            Tags=aws.TAGS_IAM)
    owner, repo = full_name.split("/")
    subjects = [f"repo:{full_name}:ref:refs/heads/main",
                f"repo:{full_name}:environment:production"]
    try:  # repositories created after 15 July 2026 add numeric IDs to the subject
        owner_id, repo_id = repo_ids(full_name)
        ids = f"repo:{owner}@{owner_id}/{repo}@{repo_id}"
        subjects += [f"{ids}:ref:refs/heads/main", f"{ids}:environment:production"]
    except OSError:
        print("Could not look up the repository IDs. For a private repository, set "
              "GITHUB_TOKEN and run again; see the Lab 7 README.")
    trust = {"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow", "Action": "sts:AssumeRoleWithWebIdentity",
        "Principal": {"Federated": provider},
        "Condition": {"StringEquals": {f"{ISSUER}:aud": "sts.amazonaws.com"},
                      "StringLike": {f"{ISSUER}:sub": subjects}}}]}
    try:
        iam.create_role(RoleName=ROLE, AssumeRolePolicyDocument=json.dumps(trust),
                        Tags=aws.TAGS_IAM)
    except iam.exceptions.EntityAlreadyExistsException:
        iam.update_assume_role_policy(RoleName=ROLE, PolicyDocument=json.dumps(trust))
    region, prefix = aws.REGION, f"arn:aws:ecr:{aws.REGION}:{account}:repository"
    policy = {"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Action": "ecr:GetAuthorizationToken", "Resource": "*"},
        {"Effect": "Allow", "Resource": f"{prefix}/{aws.PROJECT}/*", "Action": [
            "ecr:BatchCheckLayerAvailability", "ecr:InitiateLayerUpload",
            "ecr:UploadLayerPart", "ecr:CompleteLayerUpload", "ecr:PutImage",
            "ecr:DescribeRepositories", "ecr:CreateRepository",
            "ecr:BatchGetImage", "ecr:TagResource"]},
        {"Effect": "Allow", "Resource": "*", "Action": [
            "ecs:CreateCluster", "ecs:DescribeServices", "ecs:UpdateService",
            "ecs:DescribeTaskDefinition", "ecs:RegisterTaskDefinition",
            "ecs:ListTasks", "ecs:DescribeTasks", "ecs:TagResource",
            "ec2:DescribeVpcs", "ec2:DescribeSubnets", "ec2:DescribeSecurityGroups",
            "ec2:DescribeNetworkInterfaces"],
         "Condition": {"StringEquals": {"aws:RequestedRegion": region}}},
        {"Effect": "Allow", "Action": "iam:PassRole",
         "Resource": f"arn:aws:iam::{account}:role/{aws.EXECUTION_ROLE}"}]}
    iam.put_role_policy(RoleName=ROLE, PolicyName="deploy-lab07",
                        PolicyDocument=json.dumps(policy))
    print("AWS_ROLE_ARN =", iam.get_role(RoleName=ROLE)["Role"]["Arn"])


if __name__ == "__main__":
    main(sys.argv[1])
