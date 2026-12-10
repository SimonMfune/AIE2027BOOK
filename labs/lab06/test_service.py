"""Lab 6 acceptance tests, with a stub model. Run: pytest labs/lab06"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from service import QUESTIONS, FieldGuideService, build_index, evaluate  # noqa: E402
from listing_05_09 import StubLLM  # noqa: E402

INDEX = build_index()


def test_hit_rate_at_5():
    answerable = [q for q in QUESTIONS if q["answerable"]]
    hit_rate, _, _ = evaluate(INDEX, answerable)
    assert hit_rate >= 0.9


def test_declines_at_least_four_unanswerable():
    stub = StubLLM(*["NOT IN GUIDE"] * 5)  # called only if the threshold lets one by
    service = FieldGuideService(stub, INDEX)
    unanswerable = [q for q in QUESTIONS if not q["answerable"]]
    declined = [service.ask(q["question"]).declined for q in unanswerable]
    assert sum(declined) >= 4
    assert len(stub.calls) <= 1  # the threshold saved at least four model calls


def test_answer_with_correct_citation_passes():
    service = FieldGuideService(StubLLM("About 50,000 plants [page 6]."), INDEX)
    answer = service.ask("How many maize plants per hectare?")
    assert answer.cited == [6] and not answer.problem


def test_citation_of_unretrieved_page_is_flagged():
    service = FieldGuideService(StubLLM("Use Compound D [page 7]; see [page 19]."),
                                INDEX)
    answer = service.ask("Which fertiliser for maize?")
    assert "not retrieved" in answer.problem


def test_answer_without_citation_is_flagged():
    service = FieldGuideService(StubLLM("Plant about 50,000 plants."), INDEX)
    assert service.ask("How many maize plants per hectare?").problem == "no citations"
