"""Build 30 fictional documents (15 supplier invoices, 15 insurance claim forms)
with labelled fields, for Project 2. Everything is invented: the companies, people,
policy numbers and amounts. Released under CC BY 4.0, (c) 2026 S.S. Mfune.
Run: python data/documents/make_documents.py
"""
import json
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
rng = random.Random(8)
SUPPLIERS = ["Chongwe Agro Supplies Ltd", "Mumbwa Farm Inputs", "Lusaka Seed House",
             "Kafue Irrigation & Tools", "Copperbelt Packaging Co."]
PEOPLE = ["Mwila Banda", "Natasha Phiri", "Joseph Tembo", "Grace Lungu",
          "Bwalya Zulu", "Esther Mwanza", "Kelvin Sakala", "Ruth Chileshe",
          "Daniel Ngoma", "Mary Daka", "Peter Kasonde", "Alice Mumba", "Felix Chanda",
          "Ireen Musonda", "Moses Hamweemba"]
TYPES = {"motor": "MTR", "household": "HH", "travel": "TRV", "business": "BUS"}
STORIES = {"motor": "Collision at a junction; front bumper and headlamp damaged",
           "household": "Roof sheets blown off in a storm; ceiling damaged",
           "travel": "Bag lost on a flight from Johannesburg to Lusaka",
           "business": "Fire in the storeroom; stock of seed destroyed"}
ITEMS = [("Compound D, 50 kg bag", 950), ("Urea, 50 kg bag", 1100),
         ("Maize seed, 25 kg", 1450), ("Hermetic storage bag", 45),
         ("Knapsack sprayer", 780), ("Tarpaulin 4 x 6 m", 620)]  # invented prices


def fmt_date(d, style):
    return [d.isoformat(), f"{d.day} {d.strftime('%B %Y')}", d.strftime("%d/%m/%Y")][style]


def fmt_money(x, style):
    return [f"K{x:,.2f}", f"ZMW {x:.2f}", f"K {x:,.2f}"][style]


def invoice(i):
    supplier = SUPPLIERS[i % len(SUPPLIERS)]
    number = f"{supplier.split()[0][:3].upper()}-{rng.randint(10000, 99999)}"
    issued = date(2026, 9, 1) + timedelta(days=rng.randint(0, 80))
    lines = rng.sample(ITEMS, 3)
    qty = [rng.randint(1, 20) for _ in lines]
    subtotal = sum(q * p for q, (_, p) in zip(qty, lines))
    vat = round(subtotal * 0.16, 2)
    total = round(subtotal + vat, 2)
    ds, ms = rng.randint(0, 2), rng.randint(0, 2)
    rows = "\n".join(f"  {q:>3} x {name:<26} {fmt_money(q * p, ms)}"
                     for q, (name, p) in zip(qty, lines))
    text = (f"{supplier.upper()}\nTAX INVOICE\n\nInvoice No: {number}\n"
            f"Invoice date: {fmt_date(issued, ds)}\n"
            f"Due date: {fmt_date(issued + timedelta(days=30), ds)}\n"
            f"Bill to: Kulima Trust, Plot 12, Great North Road, Lusaka\n\n{rows}\n\n"
            f"Subtotal: {fmt_money(subtotal, ms)}\nVAT 16%: {fmt_money(vat, ms)}\n"
            f"TOTAL DUE: {fmt_money(total, ms)}\n")
    if supplier.startswith("Copperbelt"):  # this supplier uses its own layout
        text = (f"{supplier}\nPlot 7, Freedom Way, Kitwe\n\nINVOICE\n"
                f"Reference {number}, issued {fmt_date(issued, ds)}\n"
                f"Customer: Kulima Trust, Lusaka\n\n{rows}\n\n"
                f"Net {fmt_money(subtotal, ms)} plus VAT {fmt_money(vat, ms)}\n"
                f"Amount payable within 30 days: {fmt_money(total, ms)}\n")
    gold = {"doc_type": "invoice", "supplier": supplier, "invoice_number": number,
            "invoice_date": issued.isoformat(), "total_zmw": total}
    return text, gold


def claim(i):
    name = PEOPLE[i]
    kind = rng.choice(list(TYPES))
    policy = f"LI-{TYPES[kind]}-{rng.randint(100000, 999999)}"
    when = date(2026, 8, 1) + timedelta(days=rng.randint(0, 100))
    amount = float(rng.randrange(1500, 60000, 50))
    ds, ms = rng.randint(0, 2), rng.randint(0, 2)
    text = (f"LINGA INSURE - CLAIM FORM\n\nSection A: Policyholder\n"
            f"Full name: {name}\nPolicy number: {policy}\n"
            f"Phone: 097 {rng.randint(1000000, 9999999)}\n\n"
            f"Section B: Incident\nType of claim: {kind}\n"
            f"Date of incident: {fmt_date(when, ds)}\n"
            f"Date of this form: {fmt_date(when + timedelta(days=rng.randint(2, 20)), ds)}\n"
            f"Amount claimed: {fmt_money(amount, ms)}\n\n"
            f"Description: {STORIES[kind]}.\n")
    gold = {"doc_type": "claim", "claimant_name": name, "policy_number": policy,
            "claim_type": kind, "incident_date": when.isoformat(), "amount_zmw": amount}
    return text, gold


def scan_noise(text):
    """Imitate a poor scan: some digits read as letters, some spacing lost."""
    swaps = {"0": "O", "1": "l", "5": "S"}
    return "".join(swaps[c] if c in swaps and rng.random() < 0.25 else c for c in text)


def main():
    out = HERE / "docs"
    out.mkdir(exist_ok=True)
    records = []
    for n in range(30):
        text, gold = invoice(n) if n % 2 == 0 else claim(n // 2)
        if n in (7, 18, 25):          # three poor scans
            text = scan_noise(text)
        if n == 11:                   # a form with no policy number
            text = text.replace(f"Policy number: {gold['policy_number']}",
                                "Policy number: (not given)")
            gold["policy_number"] = None
        if n == 22:                   # an invoice with the total cut off
            text = text.split("TOTAL DUE")[0]
            gold["total_zmw"] = None
        doc_id = f"D{n + 1:02d}"
        (out / f"{doc_id}.txt").write_text(text, encoding="utf-8")
        records.append({"id": doc_id, **gold, "poor_scan": n in (7, 18, 25)})
    with open(HERE / "labels.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in records)
    print(f"Wrote {len(records)} documents to {out}")


if __name__ == "__main__":
    main()
