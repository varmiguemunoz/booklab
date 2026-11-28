"""MongoDB: the connection, the collections and the indexes the tutor searches with."""

import threading
from functools import cache

import pymongo
from langchain_mongodb.index import create_fulltext_search_index, create_vector_search_index
from pymongo.errors import OperationFailure, PyMongoError, ServerSelectionTimeoutError

from booklab import config

COLLECTIONS = ("chunks", "passages", "chats", "index_state")
VECTOR_INDEX = "chunks_vector"
TEXT_INDEX = "chunks_text"
INDEX_WAIT_SECONDS = 120
SEARCH_NOT_STARTED = 508

_preparing = threading.Lock()


class StoreError(Exception):
    """MongoDB is unreachable or refused an operation. The message is written for the reader."""


@cache
def client() -> pymongo.MongoClient:
    return pymongo.MongoClient(config.MONGODB_URI, serverSelectionTimeoutMS=3000, tz_aware=True)


def collection(name: str):
    return client()[config.MONGODB_DB][name]


def ready() -> bool:
    """Creates collections and indexes once per process; later calls return at once."""
    with _preparing:
        return _prepare()


@cache
def _prepare() -> bool:
    try:
        database = client()[config.MONGODB_DB]
        missing = set(COLLECTIONS) - set(database.list_collection_names())
        for name in missing:
            database.create_collection(name)
        collection("chunks").create_index([("book_id", 1), ("hash", 1)], unique=True)
        collection("passages").create_index([("book_id", 1)])
        collection("chats").create_index([("book_id", 1), ("updated_at", -1)])
        _search_indexes(collection("chunks"))
    except PyMongoError as error:
        _prepare.cache_clear()
        raise StoreError(explain(error)) from error
    return True


def _search_indexes(chunks) -> None:
    existing = {index["name"] for index in chunks.list_search_indexes()}
    if VECTOR_INDEX not in existing:
        create_vector_search_index(
            chunks,
            VECTOR_INDEX,
            "embedding",
            config.EMBEDDING_DIMENSIONS,
            "cosine",
            filters=["book_id"],
            wait_until_complete=INDEX_WAIT_SECONDS,
        )
    if TEXT_INDEX not in existing:
        create_fulltext_search_index(
            chunks, TEXT_INDEX, "text", wait_until_complete=INDEX_WAIT_SECONDS
        )


def explain(error: PyMongoError) -> str:
    if isinstance(error, ServerSelectionTimeoutError):
        return "MongoDB no está corriendo. Ejecuta make db y vuelve a intentarlo."
    if isinstance(error, OperationFailure) and error.code == SEARCH_NOT_STARTED:
        return "El buscador de MongoDB todavía está arrancando. Intenta en unos segundos."
    return f"MongoDB respondió con un error: {error}"
