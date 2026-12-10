# Listing 6.3  Exact search against an approximate index  (ch06/listing_06_03.py)
import time

import faiss
import numpy as np

def unit(x):
    return (x / np.linalg.norm(x, axis=1, keepdims=True)).astype("float32")


rng = np.random.default_rng(0)
n, dim, k = 100_000, 384, 10  # 100,000 chunks, embeddings of 384 numbers
topics = rng.standard_normal((1_000, dim))  # real embeddings cluster by topic
noise = 0.8 * rng.standard_normal((n, dim))
vectors = unit(topics[rng.integers(0, 1_000, n)] + noise)
queries = unit(vectors[rng.choice(n, 200)] + 0.05 * rng.standard_normal((200, dim)))

# Exact search: compare every query with every vector
start = time.perf_counter()
scores = queries @ vectors.T
exact = np.argpartition(-scores, k, axis=1)[:, :k]  # the k best, unordered
exact_ms = (time.perf_counter() - start) * 1000 / len(queries)

# Approximate search: a graph index (HNSW) that visits only some vectors
index = faiss.IndexHNSWFlat(dim, 32, faiss.METRIC_INNER_PRODUCT)
start = time.perf_counter()
index.add(vectors)
print(f"Built HNSW index in {time.perf_counter() - start:.1f} s")
for ef in (16, 64, 256):  # ef: how widely the search looks; bigger is slower
    index.hnsw.efSearch = ef
    start = time.perf_counter()
    _, found = index.search(queries, k)
    ms = (time.perf_counter() - start) * 1000 / len(queries)
    recall = np.mean([len(set(f) & set(e)) / k for f, e in zip(found, exact)])
    print(f"efSearch {ef:>3}: recall@{k} {recall:.2f}, {ms:.2f} ms per query")
print(f"Exact search:  recall@{k} 1.00, {exact_ms:.2f} ms per query")
