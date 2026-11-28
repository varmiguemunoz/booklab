import io

import pytest
from conftest import build_pdf, write_body

from app import app

TOC = [(1, "Basics", 1), (1, "Pointers", 2)]


@pytest.fixture
def client(books_dir, queued_items):
    return app.test_client()


@pytest.fixture
def queued_book(client):
    upload = {"pdf": (io.BytesIO(build_pdf(2, TOC, write=write_body)), "c.pdf")}
    book_id = client.post("/api/books", data=upload).get_json()["id"]
    client.post(f"/api/books/{book_id}/process", json={"chapters": [1, 2]})
    return book_id


def phases(client, book_id):
    chapters = client.get(f"/api/books/{book_id}/status").get_json()["chapters"]
    return [chapter["phase"] for chapter in chapters]


def test_a_chapter_can_be_paused_and_resumed(client, queued_book):
    paused = client.post(f"/api/books/{queued_book}/chapters/2/pause").get_json()
    assert [c["phase"] for c in paused["chapters"]] == ["queued", "paused"]
    resumed = client.post(f"/api/books/{queued_book}/chapters/2/resume").get_json()
    assert [c["phase"] for c in resumed["chapters"]] == ["queued", "queued"]


def test_a_chapter_can_be_taken_out_of_the_queue(client, queued_book):
    response = client.delete(f"/api/books/{queued_book}/chapters/1/queue")
    assert [c["phase"] for c in response.get_json()["chapters"]] == ["idle", "queued"]


def test_pausing_an_unknown_book_answers_404(client):
    assert client.post("/api/books/no-existe/chapters/1/pause").status_code == 404
