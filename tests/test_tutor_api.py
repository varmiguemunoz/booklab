import pytest

import tutor_api
from app import app
from booklab.tutor import chats, stream


@pytest.fixture
def client(books_dir):
    return app.test_client()


def test_an_empty_question_is_refused(client):
    assert client.post("/api/chats/x/messages", json={"text": "  "}).status_code == 400


def test_answers_arrive_as_server_sent_events(client, monkeypatch):
    def answer(chat_id, question, position):
        yield stream.event("text", text=f"{question} @ {position}")

    monkeypatch.setattr(tutor_api.stream, "answer", answer)
    response = client.post("/api/chats/x/messages", json={"text": "¿Qué?", "position": "Cap. 5"})
    assert response.mimetype == "text/event-stream"
    assert response.get_data(as_text=True) == 'data: {"type": "text", "text": "¿Qué? @ Cap. 5"}\n\n'


def test_a_chat_without_a_name_is_refused(client, monkeypatch):
    def rename(chat_id, title):
        raise ValueError("El chat necesita un nombre.")

    monkeypatch.setattr(chats, "rename", rename)
    response = client.patch("/api/chats/x", json={"title": " "})
    assert response.status_code == 400
    assert response.get_json() == {"error": "El chat necesita un nombre."}


def test_unknown_books_have_no_tutor(client):
    assert client.post("/api/books/nope/chats").status_code == 404
    assert client.get("/api/books/nope/tutor/index").status_code == 404


def test_a_chat_is_named_after_the_prose_of_its_first_question():
    question = "¿Qué hace `*p = 0;` aquí?\n\n```c\nint *p = &x;\n```"
    assert chats.title_of(question) == "¿Qué hace p = 0; aquí?"
    assert chats.title_of("```c\nint x;\n```") == ""
