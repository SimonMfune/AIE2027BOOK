# Listing 6.11  The same pipeline in LangChain  (ch06/listing_06_11.py)
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.language_models import FakeListChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.vectorstores import InMemoryVectorStore

from listing_06_05 import chunk_pages, load_pages
from listing_06_06 import LSAEmbedder
from listing_06_07 import SYSTEM


class LSAEmbeddings(Embeddings):  # adapts our embedder to LangChain's interface
    def __init__(self, embedder):
        self.embedder = embedder

    def embed_documents(self, texts):
        return self.embedder(texts).tolist()

    def embed_query(self, text):
        return self.embedder([text])[0].tolist()


chunks = chunk_pages(load_pages())
docs = [Document(c.text, metadata={"page": c.page}) for c in chunks]
store = InMemoryVectorStore.from_documents(
    docs, LSAEmbeddings(LSAEmbedder([c.text for c in chunks])))
retriever = store.as_retriever(search_kwargs={"k": 5})


def as_extracts(found):
    return "\n\n".join(f"[page {d.metadata['page']}] {d.page_content}" for d in found)


prompt = ChatPromptTemplate.from_messages(
    [("system", SYSTEM), ("human", "Extracts:\n{extracts}\n\nQuestion: {question}")])
model = FakeListChatModel(responses=["About 50,000 plants per hectare [page 6]."])
chain = ({"extracts": retriever | as_extracts, "question": RunnablePassthrough()}
         | prompt | model | StrOutputParser())

if __name__ == "__main__":
    question = "How many maize plants per hectare?"
    pages = [d.metadata["page"] for d in retriever.invoke(question)]
    print("Retrieved pages:", pages)
    print("Answer:", chain.invoke(question))
