# Chapter 7: Deployment and MLOps

Listings are named `listing_07_MM.py` to match the book; Listings 7.4, 7.5 and 7.8
are `ch07/Dockerfile.predict`, `ch07/compose.yaml` and `.github/workflows/ci.yml`.
Captured outputs are in `output/`. Run everything from the repository root.
Install with `pip install -r requirements/ch07.txt`.

| Listing | Needs | Notes |
|---|---|---|
| 7.1 to 7.3, 7.9 to 7.13 | nothing | Run offline. 7.1 is a service: start it with `uvicorn listing_07_01:app --app-dir ch07 --reload` |
| 7.4, 7.5 | Docker | Build and run commands are in the first lines of each file |
| 7.6, 7.7 | AWS credentials | Sign in first with `aws configure sso` (or `aws configure`). Region: `AWS_REGION`, default `af-south-1` |
| 7.8 | a GitHub repository | Push the repository; the workflow runs by itself |

Before Listing 7.1, 7.4 or Lab 7, create `models/lab03_pipeline.joblib` with
`python labs/lab03/train.py` (needs `data/wb_indicators.csv` from Lab 1).

`aws_basics.py` holds the AWS helpers the listings share. Every resource they create
is tagged `project=aie-ch07`; `python labs/lab07/teardown.py` deletes them all.

Listing 7.9 writes `mlflow.db` and `mlruns/` in the repository root. Delete both to
start again. `mlflow ui --backend-store-uri sqlite:///mlflow.db` shows the runs.
