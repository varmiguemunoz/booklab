"""Keeps a book's passages and chunks in MongoDB in step with its PDF and converted sections."""

import threading
from datetime import UTC, datetime

from pymongo import ReplaceOne
from pymongo.errors import PyMongoError

from booklab import ai, config, library, store
from booklab.tutor import passages
from booklab.tutor.embeddings import BookEmbeddings

BATCH = 64
_running: set[str] = set()
_lock = threading.Lock()


def start(book_id: str) -> dict:
    """Indexes in the background whatever changed since last time. Safe to call often."""
    library.load(book_id)
    store.ready()
    with _lock:
        if book_id not in _running:
            _running.add(book_id)
            _save(book_id, status="indexing", done=0, total=0, error=None)
            threading.Thread(target=_index, args=(book_id,), daemon=True).start()
    return state(book_id)


def state(book_id: str) -> dict:
    store.ready()
    saved = store.collection("index_state").find_one({"_id": book_id}) or {}
    fields = {"status": "idle", "done": 0, "total": 0, "chunks": 0, "error": None}
    return {key: saved.get(key, default) for key, default in fields.items()}


def _index(book_id: str) -> None:
    try:
        _sync(library.load(book_id))
    except (ai.AIError, PyMongoError, OSError) as error:
        message = store.explain(error) if isinstance(error, PyMongoError) else str(error)
        _save(book_id, status="error", error=message)
    finally:
        with _lock:
            _running.discard(book_id)


def _sync(book: dict) -> None:
    saved = store.collection("index_state").find_one({"_id": book["id"]}) or {}
    pdf_done = saved.get("pdf_model") == config.EMBEDDING_MODEL
    kinds = ["study"] if pdf_done else ["study", "pdf"]
    wanted = [*passages.study(book), *([] if pdf_done else passages.original(book))]
    _keep_passages(book["id"], kinds, wanted)
    chunks = store.collection("chunks")
    scope = {"book_id": book["id"], "kind": {"$in": kinds}}
    have = {doc["hash"] for doc in chunks.find(scope, {"hash": 1})}
    wanted_chunks = {c["hash"]: c for p in wanted for c in passages.chunks_of(p)}
    chunks.delete_many({**scope, "hash": {"$nin": list(wanted_chunks)}})
    new = [chunk for key, chunk in wanted_chunks.items() if key not in have]
    _save(book["id"], total=len(new))
    for first in range(0, len(new), BATCH):
        batch = new[first : first + BATCH]
        vectors = BookEmbeddings(book["id"]).embed_documents([chunk["text"] for chunk in batch])
        chunks.insert_many([{**c, "embedding": v} for c, v in zip(batch, vectors)])
        _save(book["id"], done=first + len(batch))
    count = chunks.count_documents({"book_id": book["id"]})
    _save(book["id"], status="ready", chunks=count, pdf_model=config.EMBEDDING_MODEL)


def _keep_passages(book_id: str, kinds: list[str], wanted: list[dict]) -> None:
    collection = store.collection("passages")
    ids = [passage["_id"] for passage in wanted]
    collection.delete_many({"book_id": book_id, "kind": {"$in": kinds}, "_id": {"$nin": ids}})
    if wanted:
        collection.bulk_write([ReplaceOne({"_id": p["_id"]}, p, upsert=True) for p in wanted])


def _save(book_id: str, **fields) -> None:
    fields["updated_at"] = datetime.now(UTC)
    store.collection("index_state").update_one({"_id": book_id}, {"$set": fields}, upsert=True)
