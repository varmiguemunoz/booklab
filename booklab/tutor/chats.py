"""The reader's chats about one book: list, create, rename, delete and what each one cost."""

import re
import uuid
from datetime import UTC, datetime

from booklab import store, usage

DEFAULT_TITLE = "Nuevo chat"
TITLE_CHARS = 60


def list_for(book_id: str) -> list[dict]:
    store.ready()
    found = store.collection("chats").find({"book_id": book_id}).sort("updated_at", -1)
    return [_public(chat) for chat in found]


def create(book_id: str) -> dict:
    store.ready()
    now = datetime.now(UTC)
    chat = {"_id": uuid.uuid4().hex, "book_id": book_id, "title": DEFAULT_TITLE}
    chat |= {"created_at": now, "updated_at": now, "usage": {"input": 0, "output": 0, "usd": 0}}
    store.collection("chats").insert_one(chat)
    return _public(chat)


def get(chat_id: str) -> dict:
    store.ready()
    chat = store.collection("chats").find_one({"_id": chat_id})
    if not chat:
        raise FileNotFoundError("Ese chat no existe.")
    return _public(chat)


def rename(chat_id: str, title: str) -> dict:
    title = " ".join(title.split())[:TITLE_CHARS]
    if not title:
        raise ValueError("El chat necesita un nombre.")
    get(chat_id)
    store.collection("chats").update_one({"_id": chat_id}, {"$set": {"title": title}})
    return get(chat_id)


def delete(chat_id: str) -> None:
    get(chat_id)
    store.collection("chats").delete_one({"_id": chat_id})


def touch(chat_id: str, question: str) -> None:
    """Marks the chat as just used and names it after its first question."""
    changes: dict = {"updated_at": datetime.now(UTC)}
    if get(chat_id)["title"] == DEFAULT_TITLE:
        changes["title"] = title_of(question) or DEFAULT_TITLE
    store.collection("chats").update_one({"_id": chat_id}, {"$set": changes})


def spend(book_id: str, chat_id: str, model: str, tokens: dict | None) -> dict:
    """Writes one tutor call to the usage ledger and to the chat's totals."""
    tokens = tokens or {}
    counts = [tokens.get("input_tokens", 0), tokens.get("output_tokens", 0)]
    cached = (tokens.get("input_token_details") or {}).get("cache_read", 0)
    entry = usage.record_counts(book_id, "tutor", model, counts[0], cached, counts[1])
    totals = {f"usage.{key}": entry[key] for key in ("input", "output", "usd")}
    store.collection("chats").update_one({"_id": chat_id}, {"$inc": totals})
    return {key: entry[key] for key in ("input", "cached", "output", "usd")}


def title_of(question: str) -> str:
    """The first words of a question without its code blocks or markdown marks."""
    prose = re.sub(r"```.*?(```|$)", " ", question, flags=re.S)
    return " ".join(re.sub(r"[`*_#>]", "", prose).split())[:TITLE_CHARS]


def _public(chat: dict) -> dict:
    public = {key: chat[key] for key in ("book_id", "title", "usage")}
    return {"id": chat["_id"], "updated_at": chat["updated_at"].isoformat(), **public}
