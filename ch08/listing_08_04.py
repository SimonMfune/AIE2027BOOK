# Listing 8.4  Schemas and checks for extracted fields  (ch08/listing_08_04.py)
import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

TODAY = date(2026, 12, 10)  # fixed, so the book's output never changes


class Invoice(BaseModel):
    supplier: str = Field(min_length=3)
    invoice_number: str = Field(pattern=r"^[A-Z]{3}-\d{5}$")
    invoice_date: date = Field(le=TODAY)          # not in the future
    total_zmw: float = Field(gt=0, lt=1_000_000)  # a sanity range, not a rule


class ClaimForm(BaseModel):
    claimant_name: str = Field(pattern=r"^[A-Z][a-z]+( [A-Z][a-z]+)+$")
    policy_number: str = Field(pattern=r"^LI-(MTR|HH|TRV|BUS)-\d{6}$")
    claim_type: Literal["motor", "household", "travel", "business"]
    incident_date: date = Field(le=TODAY)
    amount_zmw: float = Field(gt=0, lt=1_000_000)


SCHEMAS = {"invoice": Invoice, "claim": ClaimForm}


def field_problems(doc_type, values: dict) -> dict:
    """Check each field on its own; return {field: problem} for the failures."""
    schema, problems = SCHEMAS[doc_type], {}
    for name in schema.model_fields:
        value = values.get(name)
        if value is None:
            problems[name] = "missing"
            continue
        try:  # validate one field at a time, so one bad field does not hide others
            schema.__pydantic_validator__.validate_assignment(
                schema.model_construct(), name, value)
        except ValidationError as error:
            problems[name] = error.errors()[0]["msg"]
    return problems


def grounded(value, text) -> bool:
    """Does the value appear in the document? Numbers are compared digits-only,
    and dates in each of the formats the documents use."""
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        d = date.fromisoformat(value)
        shown = [value, f"{d.day} {d:%B %Y}", f"{d:%d/%m/%Y}"]
        return any(form in text for form in shown)
    if isinstance(value, float):  # 7992.4 matches "K7,992.40" and "ZMW 7992.40"
        digits, page = re.sub(r"\D", "", f"{value:.2f}"), re.sub(r"\D", "", text)
        return digits in page
    return str(value).lower() in text.lower()


if __name__ == "__main__":
    good = {"supplier": "Lusaka Seed House", "invoice_number": "LUS-85120",
            "invoice_date": "2026-09-25", "total_zmw": 7992.4}
    bad = {"claimant_name": "grace lungu", "policy_number": "LI-HH-90l42l",
           "claim_type": "flood", "incident_date": "2027-01-04"}
    print("invoice problems:", field_problems("invoice", good) or "none")
    for name, problem in field_problems("claim", bad).items():
        print(f"claim {name}: {problem}")
    print("grounded:", grounded(7992.4, "TOTAL DUE: K7,992.40"),
          grounded("LUS-85120", "Invoice No: LUS-85l20"))
