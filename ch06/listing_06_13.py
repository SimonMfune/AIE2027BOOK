# Listing 6.13  Tool schemas and a validating dispatcher  (ch06/listing_06_13.py)
import json
import textwrap
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, model_validator

# Made-up market-day prices in kwacha per 50 kg bag, for teaching only
PRICES = {("maize", "Chongwe"): 320, ("maize", "Mumbwa"): 300,
          ("soybean", "Chongwe"): 610, ("groundnut", "Mumbwa"): 900}


class PriceQuery(BaseModel):
    """Look up the latest Kulima Trust market-day price for a crop."""
    crop: Literal["maize", "soybean", "groundnut"]
    district: str = Field(min_length=3, description="District name, e.g. Chongwe")


class ScoutingReport(BaseModel):
    """Record a fall armyworm scouting walk for a field."""
    field_id: str = Field(pattern=r"^F\d{3}$")
    plants_checked: int = Field(gt=0, le=200)
    plants_damaged: int = Field(ge=0)

    @model_validator(mode="after")
    def damaged_not_more_than_checked(self):
        if self.plants_damaged > self.plants_checked:
            raise ValueError("plants_damaged is more than plants_checked")
        return self


def get_price(args: PriceQuery):
    price = PRICES.get((args.crop, args.district.title()))
    return {"kwacha_per_bag": price} if price else {"error": "no price recorded"}


def log_scouting(args: ScoutingReport):
    share = args.plants_damaged / args.plants_checked
    return {"saved": True, "damaged_share": round(share, 2), "act": share > 0.2}


TOOLS = {"get_price": (PriceQuery, get_price),
         "log_scouting": (ScoutingReport, log_scouting)}


def tool_specs():
    """The tool list sent to the model, in the common chat-completions format."""
    return [{"type": "function",
             "function": {"name": name, "description": model.__doc__,
                          "parameters": model.model_json_schema()}}
            for name, (model, _) in TOOLS.items()]


def dispatch(name, arguments: str) -> str:
    """Run one tool call. Errors go back to the model as text, never as a crash."""
    if name not in TOOLS:
        return json.dumps({"error": f"unknown tool {name!r}"})
    model, function = TOOLS[name]
    try:
        args = model.model_validate_json(arguments)
    except ValidationError as error:
        problems = [f"{'.'.join(map(str, e['loc'])) or 'arguments'}: {e['msg']}"
                    for e in error.errors()]
        return json.dumps({"error": "invalid arguments", "problems": problems})
    return json.dumps(function(args))


if __name__ == "__main__":
    print(textwrap.fill(json.dumps(tool_specs()[0])[:330] + " ...", 80), "\n")
    calls = [("get_price", '{"crop": "maize", "district": "chongwe"}'),
             ("log_scouting", '{"field_id": "F012", "plants_checked": 50, '
                              '"plants_damaged": 14}'),
             ("log_scouting", '{"field_id": "F013", "plants_checked": 50, '
                              '"plants_damaged": 70}'),
             ("get_price", '{"crop": "cotton", "district": "Mumbwa"}'),
             ("delete_field", '{"field_id": "F012"}')]
    for name, arguments in calls:
        print(textwrap.fill(f"{name}: {dispatch(name, arguments)}", 80,
                            subsequent_indent="    "))
