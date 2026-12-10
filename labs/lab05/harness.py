"""Lab 5 reference solution: compare backends on the 20 claim-extraction tasks.

Run from the repository root:  python labs/lab05/harness.py
Needs LLM_* and LOCAL_* settings in .env (see .env.example). Writes
labs/lab05/results.csv (one row per claim and backend) and prints a summary.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ch05"))
from listing_05_03 import Rates  # noqa: E402
from listing_05_10 import Result, extract  # noqa: E402

FIELDS = ["policy_number", "claimant_name", "claim_type", "incident_date", "amount_zmw"]
CLAIMS = [json.loads(line) for line in
          open(ROOT / "data" / "claims" / "claims.jsonl", encoding="utf-8")]


def score(claim, gold):
    """Return the wrong fields and whether a policy number was invented.

    Location is free text, so it is not scored."""
    if claim is None:
        return list(FIELDS), False
    got = json.loads(claim.model_dump_json())
    wrong = [f for f in FIELDS if got.get(f) != gold[f]]
    invented = gold["policy_number"] is None and got["policy_number"] is not None
    return wrong, invented


def run(name, llm, rates, claims=CLAIMS):
    rows = []
    for c in claims:
        try:
            r = extract(llm, c["email"])
        except RuntimeError as err:  # a request that still failed after retries
            r = Result(None, f"request failed: {err}"[:200], attempts=0)
        wrong, invented = score(r.claim, c["gold"])
        cost = (r.input_tokens * rates.input_per_m
                + r.output_tokens * rates.output_per_m) / 1_000_000
        rows.append({"backend": name, "id": c["id"], "valid": r.claim is not None,
                     "attempts": r.attempts,
                     "fields_correct": len(FIELDS) - len(wrong),
                     "wrong_fields": " ".join(wrong),
                     "invented_policy": invented, "seconds": round(r.seconds, 3),
                     "input_tokens": r.input_tokens, "output_tokens": r.output_tokens,
                     "cost_usd": round(cost, 6), "error": r.error or ""})
    return rows


def summarise(rows):
    out = {}
    for name in dict.fromkeys(r["backend"] for r in rows):
        mine = [r for r in rows if r["backend"] == name]
        n, cost = len(mine), sum(r["cost_usd"] for r in mine)
        all_right = sum(r["fields_correct"] == len(FIELDS) for r in mine)
        out[name] = {
            "schema_pass_rate": sum(r["valid"] for r in mine) / n,
            "field_accuracy": sum(r["fields_correct"] for r in mine) / (n * len(FIELDS)),
            "fully_correct": all_right,
            "invented_policies": sum(bool(r["invented_policy"]) for r in mine),
            "mean_seconds": sum(r["seconds"] for r in mine) / n,
            "usd_per_1000_claims": cost / n * 1000,
            "usd_per_correct_claim": cost / all_right if all_right else None,
        }
    return out


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    from dotenv import load_dotenv

    from listing_05_09 import ChatAPI

    load_dotenv(ROOT / ".env")
    backends = {  # USD per million tokens; see PRICING.md and update before each run
        "hosted": (ChatAPI.from_env("LLM"), Rates(0.30, 2.50)),
        "local": (ChatAPI.from_env("LOCAL"), Rates(0.0, 0.0)),
    }
    rows = [row for name, (llm, rates) in backends.items() for row in run(name, llm, rates)]
    write_csv(rows, Path(__file__).parent / "results.csv")
    for name, s in summarise(rows).items():
        print(name, json.dumps(s, indent=2, default=str))
