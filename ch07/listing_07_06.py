# Listing 7.6  Pushing an image to Amazon ECR  (ch07/listing_07_06.py)
# requires: credentials
import base64
import subprocess
import time

from aws_basics import TAGS_IAM, client


def version_tag():
    """The current Git commit if there is one, otherwise the date and time."""
    git = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                         capture_output=True, text=True)
    return git.stdout.strip() if git.returncode == 0 else time.strftime("%Y%m%d-%H%M")


def push(local_image, repo_name):
    ecr = client("ecr")
    try:
        repo = ecr.create_repository(
            repositoryName=repo_name, imageTagMutability="IMMUTABLE",
            imageScanningConfiguration={"scanOnPush": True}, tags=TAGS_IAM)
    except ecr.exceptions.RepositoryAlreadyExistsException:
        repo = ecr.describe_repositories(repositoryNames=[repo_name])
        repo = {"repository": repo["repositories"][0]}
    uri = repo["repository"]["repositoryUri"]
    auth = ecr.get_authorization_token()["authorizationData"][0]
    user, password = base64.b64decode(auth["authorizationToken"]).decode().split(":")
    subprocess.run(["docker", "login", "--username", user, "--password-stdin",
                    auth["proxyEndpoint"]], input=password, text=True, check=True)
    remote = f"{uri}:{version_tag()}"
    subprocess.run(["docker", "tag", local_image, remote], check=True)
    subprocess.run(["docker", "push", remote], check=True)
    return remote


if __name__ == "__main__":
    print("Pushed", push("income-api", "aie-ch07/income-api"))
