# Listing 7.7  Running the image on ECS with Fargate  (ch07/listing_07_07.py)
# requires: credentials
import sys

import aws_basics as aws


def task_definition(image, family="income-api", port=8000):
    ecs = aws.client("ecs")
    container = {
        "name": family, "image": image, "essential": True,
        "portMappings": [{"containerPort": port, "protocol": "tcp"}],
        "environment": [{"name": "MODEL_PATH",
                         "value": "/app/models/lab03_pipeline.joblib"}],
        "logConfiguration": {"logDriver": "awslogs", "options": {
            "awslogs-group": aws.log_group(), "awslogs-region": aws.REGION,
            "awslogs-stream-prefix": family}}}
    response = ecs.register_task_definition(
        family=family, requiresCompatibilities=["FARGATE"], networkMode="awsvpc",
        cpu="256", memory="512",  # a quarter of a vCPU and 512 MB
        executionRoleArn=aws.execution_role(), containerDefinitions=[container],
        tags=aws.TAGS)
    return response["taskDefinition"]["taskDefinitionArn"]


def run_service(task_arn, name="income-api", port=8000):
    ecs, cluster = aws.client("ecs"), aws.cluster()
    subnets, group = aws.network(port)
    network = {"awsvpcConfiguration": {"subnets": subnets, "securityGroups": [group],
                                       "assignPublicIp": "ENABLED"}}
    found = ecs.describe_services(cluster=cluster, services=[name])["services"]
    if found and found[0]["status"] == "ACTIVE":  # a new version: roll it out
        ecs.update_service(cluster=cluster, service=name, taskDefinition=task_arn)
    else:
        ecs.create_service(cluster=cluster, serviceName=name, desiredCount=1,
                           taskDefinition=task_arn, launchType="FARGATE",
                           networkConfiguration=network, tags=aws.TAGS)
    # Wait until the new version is running and the old one has stopped
    ecs.get_waiter("services_stable").wait(cluster=cluster, services=[name])
    ip = aws.public_ip(cluster, name)
    if ip is None:
        raise RuntimeError("no public IP; check the service events in the console")
    return f"http://{ip}:{port}"


if __name__ == "__main__":
    image = sys.argv[1]  # the URI printed by Listing 7.6
    url = run_service(task_definition(image))
    print(f"Service running at {url}  (try {url}/health)")
