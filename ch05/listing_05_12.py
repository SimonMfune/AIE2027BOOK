# Listing 5.12  Calling a local open-weight model  (ch05/listing_05_12.py)
# requires: network
# Needs a local model server running, with the model named in LOCAL_MODEL installed.
import json
from pathlib import Path

from dotenv import load_dotenv

from listing_05_09 import ChatAPI
from listing_05_10 import extract

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
local = ChatAPI.from_env("LOCAL")  # same class, different address and model

reply = local.complete("Answer in one sentence.", "What is an insurance excess?")
print(f"Reply in {reply.seconds:.1f} s, {reply.output_tokens} tokens:")
print(reply.text.strip())

claims_file = ROOT / "data" / "claims" / "claims.jsonl"
for c in [json.loads(line) for line in open(claims_file, encoding="utf-8")][:5]:
    r = extract(local, c["email"])
    status = "valid" if r.claim else f"FAILED: {r.error}"
    print(f"{c['id']}: {status} after {r.attempts} attempt(s), {r.seconds:.1f} s")
