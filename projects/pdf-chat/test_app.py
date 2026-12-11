"""Project 1 interface test: runs the Streamlit app headless with a stub model.
Run from the repository root: pytest projects/pdf-chat"""
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
UPLOADS = HERE / "static" / "uploads"
sys.path[:0] = [str(ROOT / "ch05"), str(ROOT / "ch08")]
import listing_05_09  # noqa: E402
from listing_08_01 import DocumentStore  # noqa: E402


class Stub:
    def complete(self, system, user, **kwargs):
        text = ("About 50,000 plants per hectare [1]." if "Question: How many" in user
                else "NOT IN DOCUMENTS")
        return listing_05_09.Completion(text, 10, 10, 0.1)


@pytest.fixture
def app(monkeypatch):
    for old in UPLOADS.glob("*.pdf"):
        old.unlink()
    guide = ROOT / "data" / "field_guide" / "kulima_field_guide.pdf"
    DocumentStore(UPLOADS).add("guide.pdf", guide.read_bytes())
    monkeypatch.setenv("LLM_MODEL", "stub")
    monkeypatch.setattr(listing_05_09.ChatAPI, "from_env",
                        staticmethod(lambda prefix: Stub()))
    yield AppTest.from_file(str(HERE / "app.py"), default_timeout=60).run()
    for old in UPLOADS.glob("*.pdf"):
        old.unlink()


def test_scanned_page_is_reported(app):
    assert "[20]" in app.warning[0].value


def test_answer_links_to_the_cited_page(app):
    app.chat_input[0].set_value("How many maize plants per hectare?").run()
    assert any("#page=6" in md.value for md in app.markdown)


def test_unanswerable_question_is_declined(app):
    app.chat_input[0].set_value("What is the price of tomatoes?").run()
    assert any(md.value == "NOT IN DOCUMENTS" for md in app.markdown)
