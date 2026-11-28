"""One answer of the tutor as server-sent events: text as it is written, searches, sources."""

import json
from collections.abc import Iterator

import openai
from langchain_core.messages import HumanMessage
from pymongo.errors import PyMongoError

from booklab import ai, library, store
from booklab.tutor import chats, graph, history

QUESTION_CHARS = 8000


def answer(chat_id: str, question: str, position: str = "") -> Iterator[str]:
    chat = chats.get(chat_id)
    book = library.load(chat["book_id"])
    settings = {"thread_id": chat["id"], "book_id": book["id"], "book_title": book["title"]}
    run = {"configurable": {**settings, "goal": book.get("goal"), "position": position[:200]}}
    chats.touch(chat_id, question)
    question_message = HumanMessage(question[:QUESTION_CHARS])
    try:
        steps = graph.agent().stream(
            {"messages": [question_message]}, run, stream_mode=["messages", "updates"]
        )
        for mode, data in steps:
            yield from _events(mode, data)
        answer = history.for_reader(graph.messages(chat_id))[-1]
        yield event("done", message=answer, chat=chats.get(chat_id))
    except (ai.AIError, openai.OpenAIError, PyMongoError, store.StoreError) as error:
        yield event("error", message=_explain(error))


def _events(mode: str, data) -> Iterator[str]:
    if mode == "messages":
        chunk, meta = data
        if meta.get("langgraph_node") == "tutor" and chunk.text:
            yield event("text", text=chunk.text)
        return
    for message in data.get("tutor", {}).get("messages", []):
        for call in message.tool_calls:
            yield event("searching", queries=call["args"].get("queries", []))
    for message in data.get("search", {}).get("messages", []):
        yield event("sources", sources=message.artifact or [])


def event(kind: str, **data) -> str:
    return f"data: {json.dumps({'type': kind, **data}, ensure_ascii=False)}\n\n"


def _explain(error: Exception) -> str:
    if isinstance(error, openai.OpenAIError):
        return ai.explain(error)
    if isinstance(error, PyMongoError):
        return store.explain(error)
    return str(error)
