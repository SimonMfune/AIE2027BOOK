# Lab 7: Two Services, One Gateway

The brief is in Chapter 7. This folder holds the reference solution. Run every
command from the repository root. PowerShell and bash commands are the same here.

| File | What it is |
|---|---|
| `gateway.py` | The gateway: API key check, forwarding, streaming, logging, redaction |
| `test_gateway.py` | Tests with both services faked: `pytest labs/lab07` |
| `Dockerfile.gateway` | The gateway image |
| `compose.yaml` | Gateway plus both services; only the gateway's port is published |
| `deploy.py` | Builds, pushes and deploys all three containers as one Fargate task |
| `setup_github_oidc.py` | Lets one GitHub repository deploy with short-lived credentials |
| `teardown.py` | Deletes everything Chapter 7 and Lab 7 created in AWS |

## 1. Run locally

1. `python labs/lab03/train.py` to save `models/lab03_pipeline.joblib`.
2. In `.env`, set `GATEWAY_KEY` to a long random string and keep the `LLM_*` settings.
3. `docker compose -f labs/lab07/compose.yaml up --build`
4. In a second terminal:
   - `curl http://localhost:8000/health`
   - `curl -X POST http://localhost:8000/predict -H "x-api-key: YOUR_KEY" -H "content-type: application/json" -d "{\"population\": 21000000, \"life_expectancy\": 66, \"electricity_access_pct\": 47, \"internet_users_pct\": 33}"`
   - `curl -N -X POST http://localhost:8000/ask -H "x-api-key: YOUR_KEY" -H "content-type: application/json" -d "{\"question\": \"How many maize plants per hectare?\"}"`
   (In Windows PowerShell, type `curl.exe`, not `curl`.)

## 2. Deploy to AWS

1. Enable the Africa (Cape Town) region in the AWS console (Account settings), then
   sign in with `aws configure sso` (or `aws configure`).
2. Create a budget: `python -c "import sys; sys.path.insert(0, 'ch07'); import aws_basics; aws_basics.budget(10, 'you@example.org')"`
3. `python labs/lab07/deploy.py` builds and pushes three images, stores both keys in
   SSM and starts the task. It prints the gateway's address. Only your current IP
   address can reach it, over plain HTTP; see the Pitfall box in Section 7.4.

## 3. Deploy from GitHub

1. Push the repository to GitHub (it must contain `models/lab03_pipeline.joblib`).
2. `python labs/lab07/setup_github_oidc.py OWNER/REPO` and copy the printed ARN.
3. On GitHub: Settings > Secrets and variables > Actions > Variables, add
   `AWS_ROLE_ARN`. Settings > Environments, create `production` and, if you like,
   add yourself as a required reviewer.
4. Push a change to `main`. The workflow tests, builds and then runs
   `deploy.py --images-only`.

Repositories created after 15 July 2026 identify themselves to AWS with numeric
owner and repository IDs as well as names. The setup script looks the IDs up. For a
private repository, first set `GITHUB_TOKEN` to a token that can read it.

## 4. Clean up

`python labs/lab07/teardown.py` and type `yes`. Run it again if the security group
is still in use; network interfaces can take a few minutes to be released.
