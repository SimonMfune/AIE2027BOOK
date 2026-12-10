# Listing 5.5  Sentence embeddings from an open-weight model  (ch05/listing_05_05.py)
# requires: network
# Downloads the embedding model named by EMBED_MODEL in .env on first use.
import json
from pathlib import Path

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from listing_05_09 import setting

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
model = SentenceTransformer(setting("EMBED_MODEL"))

pair = ["My vehicle was written off.", "The car is a total loss."]  # no shared words
tfidf = TfidfVectorizer().fit_transform(pair)
print(f"TF-IDF similarity: {cosine_similarity(tfidf)[0, 1]:.2f}")
v = model.encode(pair, normalize_embeddings=True)
print(f"Model similarity:  {float(v[0] @ v[1]):.2f}   ({v.shape[1]} dimensions)")

claims_file = ROOT / "data" / "claims" / "claims.jsonl"
claims = [json.loads(line) for line in open(claims_file, encoding="utf-8")]
vectors = model.encode([c["email"] for c in claims], normalize_embeddings=True)
for query in ["my car was hit on the road", "water leaking from the ceiling"]:
    scores = vectors @ model.encode(query, normalize_embeddings=True)
    top = scores.argsort()[::-1][:3]
    found = ", ".join(f"{claims[i]['id']} ({scores[i]:.2f})" for i in top)
    print(f"{query!r}: {found}")
