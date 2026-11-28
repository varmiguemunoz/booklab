"""JSON and streaming routes of the book tutor: indexing, chats and answers."""

from flask import Blueprint, Response, request

from booklab import library
from booklab.tutor import chats, graph, history, indexer, stream

tutor_api = Blueprint("tutor_api", __name__, url_prefix="/api")


@tutor_api.post("/books/<book_id>/tutor/index")
def start_index(book_id: str):
    return indexer.start(book_id)


@tutor_api.get("/books/<book_id>/tutor/index")
def index_state(book_id: str):
    library.load(book_id)
    return indexer.state(book_id)


@tutor_api.get("/books/<book_id>/chats")
def book_chats(book_id: str):
    return {"chats": chats.list_for(book_id)}


@tutor_api.post("/books/<book_id>/chats")
def new_chat(book_id: str):
    library.load(book_id)
    return chats.create(book_id), 201


@tutor_api.patch("/chats/<chat_id>")
def rename_chat(chat_id: str):
    body = request.get_json(silent=True, force=True) or {}
    try:
        return chats.rename(chat_id, str(body.get("title", "")))
    except ValueError as error:
        return {"error": str(error)}, 400


@tutor_api.delete("/chats/<chat_id>")
def delete_chat(chat_id: str):
    chats.delete(chat_id)
    graph.saver().delete_thread(chat_id)
    return "", 204


@tutor_api.get("/chats/<chat_id>/messages")
def chat_messages(chat_id: str):
    chats.get(chat_id)
    return {"messages": history.for_reader(graph.messages(chat_id))}


@tutor_api.post("/chats/<chat_id>/messages")
def ask(chat_id: str):
    body = request.get_json(silent=True, force=True) or {}
    question = str(body.get("text", "")).strip()
    if not question:
        return {"error": "Escribe una pregunta."}, 400
    events = stream.answer(chat_id, question, str(body.get("position", "")))
    headers = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    return Response(events, mimetype="text/event-stream", headers=headers)
