"""Prompt Lab P5.1: few-shot extraction from one claim email (Chapter 5, Section 5.6).

Sends prompts/claim_extraction_v1.md and claim C19 to the hosted model in .env, then
prints the model's raw reply, before any validation, so it can be printed in the book.
Run from the repository root:  python prompts/p5_1_prompt_lab.py > prompts/P5.1_output.txt
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ch05"))
from dotenv import load_dotenv  # noqa: E402

from listing_05_09 import ChatAPI  # noqa: E402
from listing_05_10 import PROMPT, parse  # noqa: E402

load_dotenv(ROOT / ".env")
claims = [json.loads(line) for line in open(ROOT / "data" / "claims" / "claims.jsonl",
                                            encoding="utf-8")]
claim = next(c for c in claims if c["id"] == "C19")
reply = ChatAPI.from_env("LLM").complete(PROMPT, claim["email"], json_mode=True)
print(reply.text.strip())
try:
    parse(reply.text, claim["email"])
    print("\n[validation: passed]")
except Exception as err:  # report, do not hide, a failure
    print(f"\n[validation: failed: {str(err).splitlines()[0]}]")
