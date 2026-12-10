"""Lab 5 acceptance test: the harness runs end to end with stub backends.

Run from the repository root:  pytest labs/lab05
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ch05"))
sys.path.insert(0, str(Path(__file__).parent))
from harness import CLAIMS, run, summarise, write_csv  # noqa: E402
from listing_05_03 import Rates  # noqa: E402
from listing_05_09 import StubLLM  # noqa: E402


def perfect():
    return StubLLM(*[json.dumps(c["gold"]) for c in CLAIMS])


def careless():
    """Gets every claim type wrong and returns broken JSON for the first claim."""
    replies = ["not json", "not json"]
    for c in CLAIMS[1:]:
        g = dict(c["gold"], claim_type="motor" if c["gold"]["claim_type"] != "motor"
                 else "travel")
        replies.append(json.dumps(g))
    return StubLLM(*replies)


class Broken:
    """A backend whose every request fails, as an overloaded server might."""

    def complete(self, system, user, json_mode=False):
        raise RuntimeError("503 from server: busy")


def test_failed_requests_are_recorded_not_fatal():
    rows = run("broken", Broken(), Rates(0.0, 0.0))
    assert len(rows) == 20 and not any(r["valid"] for r in rows)
    assert rows[0]["error"].startswith("request failed")


def test_harness_end_to_end(tmp_path):
    rows = run("perfect", perfect(), Rates(0.5, 1.5)) + run("careless", careless(),
                                                              Rates(0.0, 0.0))
    summary = summarise(rows)
    assert summary["perfect"]["schema_pass_rate"] == 1.0
    assert summary["perfect"]["fully_correct"] == 20
    assert summary["careless"]["schema_pass_rate"] == 19 / 20
    assert summary["careless"]["fully_correct"] == 0
    assert summary["careless"]["usd_per_correct_claim"] is None
    careless_rows = [r for r in rows if r["backend"] == "careless"]
    assert careless_rows[1]["wrong_fields"] == "claim_type"
    assert all(r["invented_policy"] is False for r in rows)
    write_csv(rows, tmp_path / "results.csv")
    assert len((tmp_path / "results.csv").read_text().splitlines()) == 41
