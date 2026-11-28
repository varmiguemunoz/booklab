import json
from types import SimpleNamespace

import pytest
from conftest import build_pdf

from booklab import ai, config, library, usage


@pytest.fixture
def book(books_dir):
    return library.import_book(build_pdf(7), "c.pdf")


@pytest.fixture
def openai_calls(monkeypatch):
    """Replaces the OpenAI client: answer n is "parte n" unless a reply is queued in .replies."""
    calls = SimpleNamespace(requests=[], replies=[])

    def create(**request):
        calls.requests.append(request)
        details = SimpleNamespace(cached_tokens=200)
        tokens = SimpleNamespace(input_tokens=1000, input_tokens_details=details, output_tokens=500)
        reply = calls.replies.pop(0) if calls.replies else f"parte {len(calls.requests)}"
        return SimpleNamespace(output_text=reply, usage=tokens)

    client = SimpleNamespace(responses=SimpleNamespace(create=create))
    monkeypatch.setattr(ai.openai, "OpenAI", lambda: client)
    return calls


def test_a_long_section_is_converted_in_parts_of_three_pages(book, openai_calls):
    chapter = book["chapters"][0]
    section = {"n": 1, "title": "Basics", "start": 1, "end": 7}
    assert ai.convert_section(book, chapter, section, "") == "parte 1\n\nparte 2\n\nparte 3"
    assert "This is the first part." in openai_calls.requests[0]["input"]
    assert "continuation" in openai_calls.requests[1]["input"]
    assert "parte 1" in openai_calls.requests[1]["input"]


def test_every_call_is_recorded_with_its_tokens_and_cost(book, openai_calls):
    ai.wrap_chapter(book, book["chapters"][0], "texto")
    assert usage.summary()["by_book"][book["id"]] == {
        "input": 1000,
        "cached": 200,
        "output": 500,
        "usd": 0.0066,
    }


def test_reasoning_effort_is_sent_only_when_configured(book, openai_calls, monkeypatch):
    ai.wrap_chapter(book, book["chapters"][0], "texto")
    monkeypatch.setattr(config, "REASONING_EFFORT", "medium")
    ai.wrap_chapter(book, book["chapters"][0], "texto")
    assert "reasoning" not in openai_calls.requests[0]
    assert openai_calls.requests[1]["reasoning"] == {"effort": "medium"}


def test_suggestions_come_back_as_picks_with_spanish_titles(book, openai_calls):
    pick = {"n": 1, "title_es": "Páginas", "relevance": 4, "why": "Aporta: x", "selected": True}
    openai_calls.replies.append(json.dumps({"chapters": [pick]}))
    assert ai.suggest_chapters(book, "punteros") == [pick]
    assert openai_calls.requests[0]["text"]["format"]["type"] == "json_schema"
