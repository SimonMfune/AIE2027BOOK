# Listing 5.11  Prompt regression tests with a stub model  (ch05/listing_05_11.py)
import json
from pathlib import Path

import pytest

from listing_05_09 import StubLLM
from listing_05_10 import PROMPT, extract

CLAIMS_FILE = Path(__file__).resolve().parents[1] / "data" / "claims" / "claims.jsonl"
CLAIMS = [json.loads(line) for line in open(CLAIMS_FILE, encoding="utf-8")]


@pytest.mark.parametrize("claim", CLAIMS, ids=[c["id"] for c in CLAIMS])
def test_correct_answers_pass_validation(claim):
    """Every correct answer must pass the schema and the grounding check."""
    result = extract(StubLLM(json.dumps(claim["gold"])), claim["email"])
    assert result.claim is not None, result.error


def test_invented_policy_number_is_rejected_then_retried():
    claim = CLAIMS[2]  # C03 gives no policy number
    invented = dict(claim["gold"], policy_number="LI-TRV-450000")
    llm = StubLLM(json.dumps(invented), json.dumps(claim["gold"]))
    result = extract(llm, claim["email"])
    assert result.attempts == 2 and result.claim.policy_number is None
    assert "rejected" in llm.calls[1]  # the retry told the model what went wrong


def test_text_around_the_json_fails_cleanly():
    result = extract(StubLLM("Sure! Here it is: {}", "still not JSON"), "An email.")
    assert result.claim is None and result.attempts == 2


RULES = ["null", "never invent a policy number", "YYYY-MM-DD"]


@pytest.mark.parametrize("rule", RULES)
def test_prompt_keeps_its_rules(rule):
    assert rule in PROMPT  # fails if someone edits the prompt and drops a rule


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
