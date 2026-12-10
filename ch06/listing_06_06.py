# Listing 6.6  Indexing chunks and retrieving matches  (ch06/listing_06_06.py)
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline

from listing_06_05 import chunk_pages, load_pages


class LSAEmbedder:
    """TF-IDF + SVD embeddings (Chapter 5): offline, fast, and repeatable."""

    def __init__(self, texts, dims=48):
        dims = min(dims, len(texts) - 1)
        self.model = make_pipeline(TfidfVectorizer(sublinear_tf=True),
                                   TruncatedSVD(dims, random_state=0))
        self.model.fit(texts)

    def __call__(self, texts):
        vectors = self.model.transform(texts)
        return vectors / (np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-12)


class VectorIndex:
    def __init__(self, chunks, embed):
        self.chunks, self.embed = chunks, embed
        self.vectors = embed([c.text for c in chunks])  # one row per chunk

    def search(self, query, k=5):
        scores = self.vectors @ self.embed([query])[0]  # cosine similarity
        best = np.argsort(-scores)[:k]
        return [(self.chunks[i], float(scores[i])) for i in best]


def build_index(size=80, overlap=20):
    chunks = chunk_pages(load_pages(), size, overlap)
    return VectorIndex(chunks, LSAEmbedder([c.text for c in chunks]))


if __name__ == "__main__":
    index = build_index()
    for question in ["How many maize plants per hectare?",
                     "My maize has small holes and sawdust in the funnel",
                     "What is the price of Compound D?"]:
        print(question)
        for chunk, score in index.search(question, k=3):
            print(f"   {score:.2f}  page {chunk.page:>2}  {chunk.text[:58]}...")
