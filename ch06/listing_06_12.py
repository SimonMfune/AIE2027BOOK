# Listing 6.12  The same pipeline in LlamaIndex  (ch06/listing_06_12.py)
from llama_index.core import Settings, VectorStoreIndex
from llama_index.core.embeddings import BaseEmbedding
from llama_index.core.llms import MockLLM
from llama_index.core.schema import TextNode

from listing_06_05 import chunk_pages, load_pages
from listing_06_06 import LSAEmbedder

chunks = chunk_pages(load_pages())
embedder = LSAEmbedder([c.text for c in chunks])


class LSAEmbedding(BaseEmbedding):  # adapts our embedder to LlamaIndex
    def _get_text_embedding(self, text):
        return embedder([text])[0].tolist()

    def _get_query_embedding(self, query):
        return embedder([query])[0].tolist()

    async def _aget_query_embedding(self, query):
        return self._get_query_embedding(query)


Settings.embed_model = LSAEmbedding()
Settings.llm = MockLLM(max_tokens=12)  # echoes placeholder text; no real model
nodes = [TextNode(text=c.text, metadata={"page": c.page}) for c in chunks]
index = VectorStoreIndex(nodes)

question = "How many maize plants per hectare?"
found = index.as_retriever(similarity_top_k=5).retrieve(question)
print("Retrieved pages:", [n.metadata["page"] for n in found])
response = index.as_query_engine(similarity_top_k=5).query(question)
print("Sources used:", [n.metadata["page"] for n in response.source_nodes])
print("Answer (mock model):", str(response)[:60])
