# Listing 6.1  Logging every call and capping spend  (ch06/listing_06_01.py)
import json
import sys
import textwrap
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ch05"))  # reuse Chapter 5's ChatAPI and StubLLM
from listing_05_03 import Rates  # noqa: E402
from listing_05_09 import LLM, Completion, StubLLM  # noqa: E402


class BudgetExceeded(RuntimeError):
    pass


class LoggedLLM:
    """Wraps any LLM: writes one JSON line per call and stops at a daily budget."""

    def __init__(self, llm: LLM, rates: Rates, log_path: Path, budget_usd: float):
        self.llm, self.rates, self.budget = llm, rates, budget_usd
        self.log_path, self.spent = log_path, 0.0

    def cost(self, reply: Completion) -> float:
        return (reply.input_tokens * self.rates.input_per_m
                + reply.output_tokens * self.rates.output_per_m) / 1_000_000

    def complete(self, system, user, json_mode=False, feature="unknown"):
        if self.spent >= self.budget:  # refuse before spending, not after
            raise BudgetExceeded(f"spent USD {self.spent:.4f} of {self.budget}")
        reply = self.llm.complete(system, user, json_mode=json_mode)
        usd = self.cost(reply)
        self.spent += usd
        record = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "feature": feature,
                  "in": reply.input_tokens, "out": reply.output_tokens,
                  "seconds": round(reply.seconds, 2), "usd": round(usd, 6)}
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
        return reply


if __name__ == "__main__":
    log = ROOT / "ch06" / "output" / "calls.jsonl"
    log.parent.mkdir(exist_ok=True)
    log.unlink(missing_ok=True)
    stub = StubLLM(*["Plant at 75 cm by 25 cm. " * 40] * 5)  # long, costly replies
    model = LoggedLLM(stub, Rates(0.30, 2.50), log, budget_usd=0.0008)
    for i in range(5):
        try:
            model.complete("Answer from the guide.", "Maize spacing?",
                           feature="field_guide_qa")
            print(f"call {i + 1}: total spent USD {model.spent:.6f}")
        except BudgetExceeded as error:
            print(f"call {i + 1}: refused ({error})")
    print(textwrap.fill(log.read_text(encoding="utf-8").splitlines()[0], 80))
