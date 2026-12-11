# Listing 8.5  Confidence checks and a review queue  (ch08/listing_08_05.py)
import json
import re
from datetime import datetime
from pathlib import Path

from listing_08_04 import SCHEMAS, field_problems, grounded

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "data" / "documents"
LABELS = {  # field: the label printed before it on the document
    "invoice": {"invoice_number": "Invoice No", "invoice_date": "Invoice date",
                "total_zmw": "TOTAL DUE"},
    "claim": {"claimant_name": "Full name", "policy_number": "Policy number",
              "claim_type": "Type of claim", "incident_date": "Date of incident",
              "amount_zmw": "Amount claimed"}}


def parse(field, raw):
    raw = raw.strip()
    if field.endswith("_date"):
        for style in ("%Y-%m-%d", "%d %B %Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(raw, style).date().isoformat()
            except ValueError:
                pass
        return None
    if field.endswith("_zmw"):
        number = re.sub(r"^(K|ZMW)\s*", "", raw).replace(",", "")
        return float(number) if re.fullmatch(r"\d+(\.\d+)?", number) else None
    return raw


def extract_with_rules(text):
    doc_type = "invoice" if "INVOICE" in text else "claim"
    values = {}
    if doc_type == "invoice":  # the supplier's name heads the page, in capitals
        values["supplier"] = text.splitlines()[0].title()
    for field, label in LABELS[doc_type].items():
        found = re.findall(rf"^{label}:\s*(.+)$", text, flags=re.M)
        values[field] = parse(field, found[0]) if len(found) == 1 else None
    return doc_type, values


def route(doc_id, text, doc_type, values, queue):
    """Accept a field only if it is present, valid and found in the text."""
    problems = field_problems(doc_type, values)
    accepted = {}
    for field in SCHEMAS[doc_type].model_fields:
        value = values.get(field)
        problem = problems.get(field) or (None if grounded(value, text)
                                          else "not found in the document")
        if problem:
            queue.append({"doc": doc_id, "field": field, "value": value,
                          "problem": problem})
        else:
            accepted[field] = value
    return accepted


def same(a, b):
    """Equal, ignoring capitals and spacing in text ("LTD" and "Ltd" agree)."""
    if isinstance(a, str) and isinstance(b, str):
        return " ".join(a.split()).casefold() == " ".join(b.split()).casefold()
    return a == b


def score(results, labels):
    accepted = wrong = routed = 0
    for doc_id, (doc_type, values, kept) in results.items():
        for field in SCHEMAS[doc_type].model_fields:
            if field in kept:
                accepted += 1
                wrong += not same(kept[field], labels[doc_id][field])
            else:
                routed += 1
    return accepted, wrong, routed


if __name__ == "__main__":
    labels = {r["id"]: r for r in map(json.loads, open(DOCS / "labels.jsonl"))}
    queue, results = [], {}
    for path in sorted((DOCS / "docs").glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        doc_type, values = extract_with_rules(text)
        results[path.stem] = (doc_type, values,
                              route(path.stem, text, doc_type, values, queue))
    accepted, wrong, routed = score(results, labels)
    print(f"{accepted + routed} fields: {accepted} accepted automatically "
          f"({wrong} of them wrong), {routed} sent to a person")
    for item in queue[:6]:
        value = "-" if item["value"] is None else item["value"]
        print(f"   review {item['doc']} {item['field']:<15} {value!s:<14} "
              f"{item['problem'][:34]}")
    out = ROOT / "ch08" / "output" / "review_queue.jsonl"
    out.write_text("".join(json.dumps(i) + "\n" for i in queue), encoding="utf-8")
