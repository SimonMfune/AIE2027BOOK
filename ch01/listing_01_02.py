# Listing 1.2  Counting words with a dictionary and Counter  (ch01/listing_01_02.py)
from collections import Counter

text = "maize price up maize price down soya price up maize stock low"

counts: dict[str, int] = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1
print(counts)

counter = Counter(text.split())
print(counter.most_common(3))
print(counts == dict(counter))
