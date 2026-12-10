# Listing 6.4  A Chroma collection with a metadata filter  (ch06/listing_06_04.py)
import chromadb
from chromadb.config import Settings
from sklearn.feature_extraction.text import TfidfVectorizer

notes = [  # (text, crop, region) from field officers' visit notes
    ("Armyworm windows on young maize leaves; advised hand picking", "maize", "II"),
    ("Groundnut pods sorted; mouldy nuts set aside for burning", "groundnut", "I"),
    ("Maize yellowing after top dressing; soil test booked for pH", "maize", "III"),
    ("Soybean seed inoculated on the morning of planting", "soybean", "II"),
    ("Basins dug in September; residues kept as mulch", "maize", "I"),
    ("Cassava cuttings with twisted yellow leaves rejected", "cassava", "III"),
]
texts = [t for t, _, _ in notes]
vectoriser = TfidfVectorizer().fit(texts)  # stand-in embeddings that need no download


def embed(batch):
    return vectoriser.transform(batch).toarray().tolist()


client = chromadb.EphemeralClient(Settings(anonymized_telemetry=False))  # in memory
notes_db = client.create_collection("visit_notes", embedding_function=None,
                                    metadata={"hnsw:space": "cosine"})
notes_db.add(ids=[f"n{i}" for i in range(len(notes))], documents=texts,
             embeddings=embed(texts),
             metadatas=[{"crop": c, "region": r} for _, c, r in notes])

question = "maize leaves turning yellow"
filters = [None, {"crop": "maize"},
           {"$and": [{"crop": "maize"}, {"region": "III"}]}]
for where in filters:
    hits = notes_db.query(query_embeddings=embed([question]), n_results=2,
                          where=where)
    print(f"filter={where}")
    for doc, meta, dist in zip(hits["documents"][0], hits["metadatas"][0],
                               hits["distances"][0]):
        label = f"[{meta['crop']}, region {meta['region']}]"
        print(f"   {1 - dist:.2f}  {label:<20} {doc[:40]}...")
