# Listing 5.3  Estimating the monthly cost of an LLM feature  (ch05/listing_05_03.py)
from dataclasses import dataclass

KWACHA_PER_USD = 26  # the book's teaching rate; check today's rate before quoting


@dataclass
class Rates:
    """Prices in USD per million tokens: illustrative, not any provider's."""
    input_per_m: float
    output_per_m: float


def monthly_cost(requests_per_day, input_tokens, output_tokens, rates, days=30):
    per_request = (input_tokens * rates.input_per_m
                   + output_tokens * rates.output_per_m) / 1_000_000
    return per_request * requests_per_day * days


if __name__ == "__main__":
    rates = Rates(input_per_m=0.50, output_per_m=1.50)  # illustrative
    # 400 claim emails a day; about 430 tokens in and 85 out, as Listing 5.10 measured
    usd = monthly_cost(400, input_tokens=430, output_tokens=85, rates=rates)
    print(f"Per month: USD {usd:,.2f}  (K{usd * KWACHA_PER_USD:,.0f})")
    usd_big = monthly_cost(400, 430, 85, Rates(input_per_m=5.0, output_per_m=15.0))
    print(f"At ten times the rates: USD {usd_big:,.2f}  "
          f"(K{usd_big * KWACHA_PER_USD:,.0f})")
    usd_rag = monthly_cost(400, 430 + 3_000, 85, rates)  # 3,000 tokens of context
    print(f"With 3,000 tokens of retrieved context: USD {usd_rag:,.2f}")
