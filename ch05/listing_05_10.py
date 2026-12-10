# Listing 5.10  Extracting claim fields as validated JSON  (ch05/listing_05_10.py)
# requires: credentials
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from listing_05_09 import LLM

ROOT = Path(__file__).resolve().parents[1]
PROMPT = (ROOT / "prompts" / "claim_extraction_v1.md").read_text(encoding="utf-8")
POLICY = r"^LI-(MTR|HH|TRV|BUS)-\d{6}$"  # the format of Linga Insure's numbers


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid")  # reject keys we did not ask for
    policy_number: Annotated[str, Field(pattern=POLICY)] | None
    claimant_name: Annotated[str, Field(min_length=2)]
    claim_type: Literal["motor", "household", "travel", "business"]
    incident_date: date | None
    amount_zmw: Annotated[float, Field(ge=0)] | None
    location: str | None


@dataclass
class Result:
    claim: Claim | None
    error: str | None
    attempts: int
    input_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0


def parse(text: str, email: str) -> Claim:
    claim = Claim.model_validate_json(text)  # raises ValidationError if malformed
    if claim.policy_number and claim.policy_number not in email:  # grounding check
        raise ValueError(f"policy number {claim.policy_number} is not in the email")
    return claim


def extract(llm: LLM, email: str, retries: int = 1) -> Result:
    result, user = Result(None, None, 0), email
    while result.attempts <= retries:
        reply = llm.complete(PROMPT, user, json_mode=True)
        result.attempts += 1
        result.input_tokens += reply.input_tokens
        result.output_tokens += reply.output_tokens
        result.seconds += reply.seconds
        try:
            result.claim, result.error = parse(reply.text, email), None
            return result
        except (ValidationError, ValueError) as err:
            result.error = str(err).splitlines()[0]
            user = (f"{email}\n\nYour previous reply was rejected: {result.error}\n"
                    "Reply again with corrected JSON only.")
    return result


if __name__ == "__main__":
    from dotenv import load_dotenv

    from listing_05_09 import ChatAPI

    load_dotenv(ROOT / ".env")
    llm = ChatAPI.from_env("LLM")
    claims_file = ROOT / "data" / "claims" / "claims.jsonl"
    claims = [json.loads(line) for line in open(claims_file, encoding="utf-8")]
    for c in claims[:5]:
        r = extract(llm, c["email"])
        if r.claim is None:
            print(f"{c['id']}: FAILED after {r.attempts} attempts: {r.error}")
            continue
        got = json.loads(r.claim.model_dump_json())
        wrong = [k for k, v in c["gold"].items() if k != "location" and got[k] != v]
        print(f"{c['id']}: attempts {r.attempts}, {r.seconds:.1f} s, "
              f"{r.input_tokens}+{r.output_tokens} tokens, "
              f"wrong fields: {wrong or 'none'}")
        print(f"      policy {r.claim.policy_number}, date {r.claim.incident_date}, "
              f"amount {r.claim.amount_zmw}")
