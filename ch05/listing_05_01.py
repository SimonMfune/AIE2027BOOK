# Listing 5.1  A byte-pair encoding tokeniser from scratch  (ch05/listing_05_01.py)
import csv
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def words(text):
    return re.findall(r"\w+|[^\w\s]", text.lower())


def train_bpe(text, n_merges):
    """Learn merges: repeatedly join the most frequent pair of adjacent symbols."""
    vocab = Counter(tuple(w) + ("</w>",) for w in words(text))  # </w> ends a word
    merges = []
    for _ in range(n_merges):
        pairs = Counter()
        for symbols, freq in vocab.items():
            for pair in zip(symbols, symbols[1:]):
                pairs[pair] += freq
        if not pairs:
            break
        best = max(pairs, key=pairs.get)
        merges.append(best)
        vocab = Counter({merge_pair(s, best): f for s, f in vocab.items()})
    return merges


def merge_pair(symbols, pair):
    out, i = [], 0
    while i < len(symbols):
        if i < len(symbols) - 1 and (symbols[i], symbols[i + 1]) == pair:
            out.append(symbols[i] + symbols[i + 1])
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return tuple(out)


def tokenise(text, merges):
    tokens = []
    for w in words(text):
        symbols = tuple(w) + ("</w>",)
        for pair in merges:  # apply the merges in the order they were learned
            symbols = merge_pair(symbols, pair)
        tokens.extend(symbols)
    return tokens


if __name__ == "__main__":
    merges = train_bpe((DATA / "udhr_english.txt").read_text(encoding="utf-8"), 400)
    print("First merges:", merges[:6])
    print("Tokens:", tokenise("Everyone has the right to insurance.", merges))

    rows = list(csv.DictReader(open(DATA / "udhr_article1.csv", encoding="utf-8")))
    english = len(tokenise(rows[0]["text"], merges))
    print(f"\nArticle 1 of the UDHR  {'words':>5} {'tokens':>6} {'vs English':>10}")
    for row in rows:
        n_tokens = len(tokenise(row["text"], merges))
        print(f"{row['language']:22} {len(words(row['text'])):>5} {n_tokens:>6} "
              f"{n_tokens / english:>10.2f}")
