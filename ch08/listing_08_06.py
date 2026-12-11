# Listing 8.6  A model extractor, checked against the rules  (ch08/listing_08_06.py)
# requires: credentials
import json
import sys

from dotenv import load_dotenv

from listing_08_05 import DOCS, ROOT, extract_with_rules, route, same, score

sys.path.insert(0, str(ROOT / "ch05"))
from listing_05_09 import ChatAPI  # noqa: E402

PROMPT = """Extract fields from the document. Reply with JSON only.
For an invoice: {"doc_type": "invoice", "supplier", "invoice_number",
"invoice_date" (YYYY-MM-DD), "total_zmw" (number, the amount payable)}.
For an insurance claim form: {"doc_type": "claim", "claimant_name",
"policy_number", "claim_type" (motor, household, travel or business),
"incident_date" (YYYY-MM-DD), "amount_zmw" (number)}.
Copy text exactly as printed. Use null for anything missing or unreadable;
never guess or correct a value."""


def extract_with_model(text, llm):
    try:
        values = json.loads(llm.complete(PROMPT, text, json_mode=True).text)
    except (json.JSONDecodeError, RuntimeError):
        return None, {}
    return values.pop("doc_type", None), values


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    llm = ChatAPI.from_env("LLM")
    labels = {r["id"]: r for r in map(json.loads, open(DOCS / "labels.jsonl"))}
    queue, results, disagree = [], {}, 0
    for path in sorted((DOCS / "docs").glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        doc_type, values = extract_with_model(text, llm)
        rules_type, rules = extract_with_rules(text)
        doc_type = doc_type if doc_type in ("invoice", "claim") else rules_type
        for field, value in rules.items():  # two methods that disagree: ask a person
            if value is not None and values.get(field) is not None and not same(
                    values[field], value):
                values[field], disagree = None, disagree + 1
        results[path.stem] = (doc_type, values,
                              route(path.stem, text, doc_type, values, queue))
    accepted, wrong, routed = score(results, labels)
    print(f"{accepted + routed} fields: {accepted} accepted automatically "
          f"({wrong} of them wrong), {routed} sent to a person; "
          f"{disagree} disagreements with the rules")
