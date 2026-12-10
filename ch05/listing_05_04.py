# Listing 5.4  TF-IDF and SVD embeddings with cosine search  (ch05/listing_05_04.py)
import json
from pathlib import Path

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer

DATA = Path(__file__).resolve().parents[1] / "data" / "claims" / "claims.jsonl"
claims = [json.loads(line) for line in open(DATA, encoding="utf-8")]
texts = [c["email"] for c in claims]

embed = make_pipeline(
    TfidfVectorizer(stop_words="english"),  # one column per word, weighted by rarity
    TruncatedSVD(n_components=8, random_state=0),  # squeeze to 8 dense dimensions
    Normalizer(),  # unit length, so a dot product is the cosine similarity
)
vectors = embed.fit_transform(texts)
print("Embedding shape:", vectors.shape)


def search(query, k=3):
    q = embed.transform([query])[0]
    scores = vectors @ q
    for i in np.argsort(scores)[::-1][:k]:
        kind, first_line = claims[i]["gold"]["claim_type"], texts[i].splitlines()[1]
        print(f"  {scores[i]:.2f}  {claims[i]['id']}  {kind:9}  {first_line[:48]}")


for query in ["my car was hit on the road", "water leaking from the ceiling"]:
    print(f"\nQuery: {query}")
    search(query)
