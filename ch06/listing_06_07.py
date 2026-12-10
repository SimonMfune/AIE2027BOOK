# Listing 6.7  A grounded answer with page citations  (ch06/listing_06_07.py)
import re
import textwrap
from dataclasses import dataclass, field

from listing_06_01 import StubLLM
from listing_06_06 import build_index

SYSTEM = """You answer questions for farmers using ONLY the extracts from the
Kulima Trust Field Guide given below. After each sentence, cite the page it came
from like this: [page 6]. If the extracts do not contain the answer, reply with
exactly: NOT IN GUIDE. Do not use any other knowledge."""


@dataclass
class Answer:
    text: str
    cited: list[int] = field(default_factory=list)
    retrieved: list[int] = field(default_factory=list)
    declined: bool = False
    problem: str = ""


def build_prompt(question, hits):
    extracts = "\n\n".join(f"[page {c.page}] {c.text}" for c, _ in hits)
    return f"Extracts:\n{extracts}\n\nQuestion: {question}"


def answer(question, index, llm, k=5):
    hits = index.search(question, k)
    reply = llm.complete(SYSTEM, build_prompt(question, hits)).text.strip()
    retrieved = sorted({c.page for c, _ in hits})
    if reply.upper().startswith("NOT IN GUIDE"):
        return Answer(reply, retrieved=retrieved, declined=True)
    cited = sorted({int(p) for p in re.findall(r"\[page (\d+)\]", reply)})
    result = Answer(reply, cited, retrieved)
    if not cited:
        result.problem = "no citations"
    elif set(cited) - set(retrieved):  # cites a page we never showed the model
        result.problem = f"cites pages not retrieved: {set(cited) - set(retrieved)}"
    return result


if __name__ == "__main__":
    index = build_index()
    stub = StubLLM("About 50,000 plants per hectare [page 6].",
                   "Use Compound D at planting [page 7] and urea later [page 12].",
                   "NOT IN GUIDE")
    for q in ["How many maize plants per hectare?", "Which fertiliser for maize?",
              "How often should I water tomato seedlings?"]:
        a = answer(q, index, stub)
        print(f"{q}\n   reply: {a.text}")
        print(f"   retrieved {a.retrieved}, cited {a.cited}, declined={a.declined}")
        print(f"   problem: {a.problem or 'none'}")
    print("\nThe start of what the model saw for the last question:")
    print(textwrap.fill(stub.calls[-1][:200] + "...", 80))
