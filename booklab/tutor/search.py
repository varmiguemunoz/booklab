"""Finds the passages of a book that answer a question, asked in several phrasings."""

from collections import defaultdict

from langchain_mongodb import MongoDBAtlasVectorSearch
from langchain_mongodb.retrievers import MongoDBAtlasHybridSearchRetriever

from booklab import config, store
from booklab.tutor.embeddings import BookEmbeddings

HITS_PER_QUERY = 12
PASSAGES = 5
RANK_CONSTANT = 60  # standard reciprocal rank fusion constant


def find(book_id: str, queries: list[str]) -> list[dict]:
    """The best passages for all queries together, most relevant first."""
    store.ready()
    retriever = _retriever(book_id)
    rankings = [[doc.metadata["passage"] for doc in retriever.invoke(q)] for q in queries]
    best = fuse(rankings)[:PASSAGES]
    found = {p["_id"]: p for p in store.collection("passages").find({"_id": {"$in": best}})}
    return [found[key] for key in best if key in found]


def fuse(rankings: list[list[str]]) -> list[str]:
    """Reciprocal rank fusion: what ranks high in many lists comes first."""
    scores: dict[str, float] = defaultdict(float)
    for ranking in rankings:
        for rank, key in enumerate(dict.fromkeys(ranking)):
            scores[key] += 1 / (RANK_CONSTANT + rank)
    return sorted(scores, key=lambda key: scores[key], reverse=True)


def context(passages: list[dict]) -> str:
    """The passages as the model reads them, numbered so it can cite them."""
    blocks = [f"[{n}] {label(p)}\n{p['text']}" for n, p in enumerate(passages, start=1)]
    return "\n\n---\n\n".join(blocks) or "No se encontró nada sobre esto en el libro."


def label(passage: dict) -> str:
    first, last = passage["pages"]
    pages = f"p. {first}" if first == last else f"p. {first}–{last}"
    where = "tus notas" if passage["kind"] == "study" else "libro original"
    parts = [passage["chapter_title"], passage["title"], f"{pages} ({where})"]
    return " · ".join(part for part in parts if part)


def citation(passage: dict) -> dict:
    return {"label": label(passage), "anchor": passage.get("anchor")}


def _retriever(book_id: str) -> MongoDBAtlasHybridSearchRetriever:
    vectors = MongoDBAtlasVectorSearch(
        store.collection("chunks"),
        BookEmbeddings(book_id),
        index_name=store.VECTOR_INDEX,
        dimensions=config.EMBEDDING_DIMENSIONS,
        auto_create_index=False,
    )
    return MongoDBAtlasHybridSearchRetriever(
        vectorstore=vectors,
        search_index_name=store.TEXT_INDEX,
        k=HITS_PER_QUERY,
        pre_filter={"book_id": book_id},
    )
