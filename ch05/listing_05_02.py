# Listing 5.2  Counting tokens with a production tokeniser  (ch05/listing_05_02.py)
# requires: network
# Downloads the tokeniser named by TOKENIZER_MODEL in .env on first use.
import csv
import json
from pathlib import Path

from dotenv import load_dotenv
from transformers import AutoTokenizer

from listing_05_09 import setting

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
tok = AutoTokenizer.from_pretrained(setting("TOKENIZER_MODEL"))
print(f"Vocabulary size: {tok.vocab_size:,}")

ids = tok.encode("Everyone has the right to insurance.", add_special_tokens=False)
print("Pieces:", tok.convert_ids_to_tokens(ids))

DATA = ROOT / "data"
rows = list(csv.DictReader(open(DATA / "udhr_article1.csv", encoding="utf-8")))
english = len(tok.encode(rows[0]["text"], add_special_tokens=False))
print(f"\nArticle 1 of the UDHR  {'tokens':>6} {'vs English':>10}")
for row in rows:
    n = len(tok.encode(row["text"], add_special_tokens=False))
    print(f"{row['language']:22} {n:>6} {n / english:>10.2f}")

claims = [json.loads(line) for line in open(DATA / "claims" / "claims.jsonl")]
counts = [len(tok.encode(c["email"], add_special_tokens=False)) for c in claims]
print(f"\nClaim emails: {sum(counts):,} tokens in total, "
      f"{sum(counts) / len(counts):.0f} on average, {max(counts)} at most")
