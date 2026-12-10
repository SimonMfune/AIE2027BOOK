# Listing 5.7  The generation loop with a tiny bigram model  (ch05/listing_05_07.py)
import json
import re
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[1] / "data" / "claims" / "claims.jsonl"
text = " ".join(json.loads(line)["email"] for line in open(DATA, encoding="utf-8"))
tokens = re.findall(r"[a-z']+|[.,]", text.lower())

following = defaultdict(Counter)  # "training": count which word follows which
for a, b in zip(tokens, tokens[1:]):
    following[a][b] += 1
print(f"{len(tokens):,} training tokens, {len(following):,} distinct words")


def generate(prompt, steps=20, temperature=0.0, seed=0):
    rng = np.random.default_rng(seed)
    out = prompt.split()
    for _ in range(steps):  # the loop every language model runs
        options = following[out[-1]]  # 1. score the possible next tokens
        if not options:
            break
        words, counts = list(options), np.array(list(options.values()), float)
        if temperature == 0:  # 2. pick one: greedy...
            nxt = words[int(counts.argmax())]
        else:  # ...or sample, sharpened or flattened by temperature
            p = counts ** (1 / temperature)
            nxt = rng.choice(words, p=p / p.sum())
        out.append(nxt)  # 3. append it and go round again
    return " ".join(out)


def show(label, text):
    pad = " " * 11
    print(textwrap.fill(text, 78, initial_indent=label.ljust(11),
                        subsequent_indent=pad))


show("Greedy:", generate("my car"))
for seed in (1, 2):
    show("T = 1.0:", generate("my car", temperature=1.0, seed=seed))
