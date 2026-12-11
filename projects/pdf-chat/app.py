# Listing 8.2  The Streamlit interface, with cited answers  (projects/pdf-chat/app.py)
# Run from the repository root:  streamlit run projects/pdf-chat/app.py
import os
import re
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "ch05"), str(ROOT / "ch08")]
from listing_05_09 import ChatAPI  # noqa: E402
from listing_08_01 import DocumentStore  # noqa: E402
from listing_08_03 import THRESHOLD  # noqa: E402  (tested in CI)

load_dotenv(ROOT / ".env")
RULES = """Answer ONLY from the numbered extracts. After each sentence, cite the
extract it came from, like [2]. If the extracts do not contain the answer, reply
with exactly: NOT IN DOCUMENTS."""


@st.cache_resource  # one store per server process, shared by every visitor
def get_store():
    return DocumentStore(HERE / "static" / "uploads")


def answer(question, store, llm):
    hits = store.search(question, 5)
    if not hits or hits[0][1] < THRESHOLD:
        return "NOT IN DOCUMENTS", []
    numbered = enumerate(hits, start=1)
    extracts = "\n\n".join(f"[{i}] {chunk.text}" for i, (chunk, _) in numbered)
    prompt = f"Extracts:\n{extracts}\n\nQuestion: {question}"
    reply = llm.complete(RULES, prompt).text
    numbers = {int(n) for n in re.findall(r"\[(\d)\]", reply)}
    cited = sorted(n for n in numbers if 1 <= n <= len(hits))  # ignore invented ones
    return reply, [hits[n - 1][0] for n in cited]


st.title("Chat with your PDFs")
store = get_store()
files = st.file_uploader("Add PDFs", type="pdf", accept_multiple_files=True)
for f in files or []:
    if store.add(f.name, f.getvalue()):
        st.success(f"Indexed {f.name}")
for name, empty in store.empty_pages.items():
    if empty:
        st.warning(f"{name}: pages {empty} have no text (scanned?) and "
                   "cannot be searched")

question = st.chat_input("Ask a question about your documents")
if question:
    if not os.getenv("LLM_MODEL"):
        st.error("Set the LLM_* settings in .env (Chapter 5) to get answers.")
        st.stop()
    reply, sources = answer(question, store, ChatAPI.from_env("LLM"))
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        st.write(reply)
        for chunk in sources:  # each citation opens the PDF at the right page
            name = store.source(chunk)
            st.markdown(f"- [{name}, page {chunk.page}]"
                        f"(app/static/uploads/{name}#page={chunk.page})")
