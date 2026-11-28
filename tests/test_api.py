import io

import pytest
from conftest import build_pdf, write_body

from app import app
from booklab import ai

TOC = [(1, "Basics", 1), (1, "Pointers", 2)]


@pytest.fixture
def client(books_dir):
    return app.test_client()


@pytest.fixture
def book_id(client):
    upload = {"pdf": (io.BytesIO(build_pdf(2, TOC, write=write_body)), "c.pdf")}
    return client.post("/api/books", data=upload).get_json()["id"]


def test_the_library_starts_empty(client):
    assert client.get("/api/books").get_json() == []


def test_importing_something_that_is_not_a_pdf_explains_why(client):
    upload = {"pdf": (io.BytesIO(b"hola"), "notas.pdf")}
    response = client.post("/api/books", data=upload)
    assert (response.status_code, response.get_json()) == (
        400,
        {"error": "El archivo no es un PDF válido."},
    )


def test_unknown_books_answer_404_with_a_message(client):
    response = client.get("/api/books/no-existe")
    assert (response.status_code, response.get_json()) == (404, {"error": "Ese libro no existe."})


def test_suggestions_are_saved_with_the_goal(client, book_id, monkeypatch):
    picks = [{"n": 2, "relevance": 5, "why": "Aporta: punteros", "selected": True}]
    monkeypatch.setattr(ai, "suggest_chapters", lambda book, goal: picks)
    client.post(f"/api/books/{book_id}/suggest", json={"goal": " punteros "})
    book = client.get(f"/api/books/{book_id}").get_json()
    assert (book["goal"], [c["selected"] for c in book["chapters"]]) == ("punteros", [False, True])


def test_a_failed_suggestion_answers_502_with_the_reason(client, book_id, monkeypatch):
    def fail(book, goal):
        raise ai.AIError("Falta OPENAI_API_KEY en el archivo .env o no es válida.")

    monkeypatch.setattr(ai, "suggest_chapters", fail)
    response = client.post(f"/api/books/{book_id}/suggest", json={"goal": "punteros"})
    assert response.status_code == 502
    assert "OPENAI_API_KEY" in response.get_json()["error"]


def test_processing_stores_the_selection_and_reports_progress(client, book_id, monkeypatch):
    monkeypatch.setattr("booklab.jobs._pending.put", lambda item: None)
    report = client.post(f"/api/books/{book_id}/process", json={"chapters": [1]}).get_json()
    assert report["chapters"] == [{"n": 1, "done": 0, "total": 1, "phase": "queued"}]


def test_regenerating_a_chapter_clears_it_and_queues_it_again(client, book_id, monkeypatch):
    monkeypatch.setattr("booklab.jobs._pending.put", lambda item: None)
    client.post(f"/api/books/{book_id}/process", json={"chapters": [1]})
    report = client.post(f"/api/books/{book_id}/chapters/1/regenerate").get_json()
    assert report["chapters"][0]["phase"] == "queued"


def test_spending_starts_at_zero(client):
    assert client.get("/api/usage").get_json()["total"]["usd"] == 0
