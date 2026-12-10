"""Lab 7: deploy the gateway and both services to ECS on Fargate as one task.

First deployment, from your machine (needs Docker, AWS credentials and .env):
    python labs/lab07/deploy.py
Later deployments of new code, as the GitHub Actions job does:
    python labs/lab07/deploy.py --images-only
Remove everything afterwards with labs/lab07/teardown.py.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ch07"))
import aws_basics as aws  # noqa: E402
from listing_07_06 import push  # noqa: E402
from listing_07_07 import run_service  # noqa: E402

FAMILY = SERVICE = "lab07"
IMAGES = {  # container name: (Dockerfile, ECR repository)
    "gateway": ("labs/lab07/Dockerfile.gateway", "aie-ch07/gateway"),
    "predict": ("ch07/Dockerfile.predict", "aie-ch07/income-api"),
    "assistant": ("ch07/Dockerfile.assistant", "aie-ch07/guide-api"),
}
PORTS = {"gateway": 8000, "predict": 8001, "assistant": 8002}


def build_and_push():
    uris = {}
    for name, (dockerfile, repo) in IMAGES.items():
        subprocess.run(["docker", "build", "--pull", "-f", dockerfile, "-t", name,
                        "."], cwd=ROOT, check=True)
        uris[name] = push(name, repo)
    return uris


def secret(name):
    """Store the value from the environment if there is one; return the ARN."""
    path = f"/{aws.PROJECT}/{name.lower()}"
    if os.getenv(name):
        return aws.put_secret(path, os.environ[name])
    return aws.client("ssm").get_parameter(Name=path)["Parameter"]["ARN"]


def container(name, image, env=(), secrets=()):
    port = PORTS[name]
    command = {"predict": ["uvicorn", "listing_07_01:app", "--app-dir", "ch07"],
               "assistant": ["uvicorn", "listing_07_03:create_app", "--factory",
                             "--app-dir", "ch07"]}
    spec = {"name": name, "image": image, "essential": True,
            "portMappings": [{"containerPort": port}],
            "environment": [{"name": k, "value": v} for k, v in env],
            "secrets": [{"name": k, "valueFrom": v} for k, v in secrets],
            "logConfiguration": {"logDriver": "awslogs", "options": {
                "awslogs-group": aws.LOG_GROUP, "awslogs-region": aws.REGION,
                "awslogs-stream-prefix": name}}}
    if name in command:  # the containers share one network, so each needs a port
        spec["command"] = command[name] + ["--host", "0.0.0.0", "--port", str(port)]
    return spec


def full_deploy():
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    uris = build_and_push()
    llm_key, gateway_key = secret("LLM_API_KEY"), secret("GATEWAY_KEY")
    role = aws.execution_role([llm_key, gateway_key])
    aws.log_group()
    containers = [
        container("gateway", uris["gateway"],
                  env=[("PREDICT_URL", "http://localhost:8001"),
                       ("ASSISTANT_URL", "http://localhost:8002")],
                  secrets=[("GATEWAY_KEY", gateway_key)]),
        container("predict", uris["predict"]),
        container("assistant", uris["assistant"],
                  env=[("LLM_BASE_URL", os.environ["LLM_BASE_URL"]),
                       ("LLM_MODEL", os.environ["LLM_MODEL"])],
                  secrets=[("LLM_API_KEY", llm_key)])]
    task = aws.client("ecs").register_task_definition(
        family=FAMILY, requiresCompatibilities=["FARGATE"], networkMode="awsvpc",
        cpu="512", memory="1024", executionRoleArn=role,
        containerDefinitions=containers, tags=aws.TAGS)
    return run_service(task["taskDefinition"]["taskDefinitionArn"], SERVICE, 8000)


def images_only():
    """New images, same settings: copy the running task definition and swap images."""
    ecs = aws.client("ecs")
    current = ecs.describe_services(cluster=aws.PROJECT, services=[SERVICE])
    arn = current["services"][0]["taskDefinition"]
    task = ecs.describe_task_definition(taskDefinition=arn)["taskDefinition"]
    uris = build_and_push()
    for spec in task["containerDefinitions"]:
        spec["image"] = uris[spec["name"]]
    keep = ["family", "requiresCompatibilities", "networkMode", "cpu", "memory",
            "executionRoleArn", "containerDefinitions"]
    new = ecs.register_task_definition(**{k: task[k] for k in keep}, tags=aws.TAGS)
    return run_service(new["taskDefinition"]["taskDefinitionArn"], SERVICE, 8000)


if __name__ == "__main__":
    url = images_only() if "--images-only" in sys.argv else full_deploy()
    print(f"Gateway running at {url}  (try {url}/health)")
