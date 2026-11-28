"""Cuts a book into passages the tutor quotes and the small chunks it finds them by."""

import hashlib

from langchain_text_splitters import RecursiveCharacterTextSplitter

from booklab import config, paths, text

PDF_PAGES_PER_PASSAGE = 2
CHUNK_CHARS = 900
OVERLAP_CHARS = 150

_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_CHARS, chunk_overlap=OVERLAP_CHARS)


def chunks_of(passage: dict) -> list[dict]:
    heading = " — ".join(filter(None, [passage["chapter_title"], passage["title"]]))
    pieces = _splitter.split_text(passage["text"])
    return [_chunk(passage, n, f"{heading}\n{piece}") for n, piece in enumerate(pieces)]


def _chunk(passage: dict, n: int, body: str) -> dict:
    key = f"{config.EMBEDDING_MODEL}|{passage['_id']}|{n}|{body}"
    return {
        "book_id": passage["book_id"],
        "kind": passage["kind"],
        "passage": passage["_id"],
        "chapter_n": passage["chapter_n"],
        "text": body,
        "hash": hashlib.sha1(key.encode()).hexdigest(),
    }


def study(book: dict):
    """The sections already converted into Spanish."""
    for chapter in book["chapters"]:
        for section in chapter.get("sections", []):
            file = paths.section(book["id"], chapter["n"], section["n"])
            if file.exists():
                body = file.read_text()
                title = body.splitlines()[0].lstrip("# ") if body.startswith("#") else ""
                pages = (section["start"], section["end"])
                anchor = f"c{chapter['n']}-s{section['n']}"
                yield _passage(
                    book,
                    "study",
                    chapter,
                    section["n"],
                    title or section["title"],
                    pages,
                    body,
                    anchor,
                )


def original(book: dict):
    """The original PDF, a few pages at a time."""
    source = paths.source(book["id"])
    for chapter in book["chapters"]:
        for first in range(chapter["start"], chapter["end"] + 1, PDF_PAGES_PER_PASSAGE):
            last = min(first + PDF_PAGES_PER_PASSAGE - 1, chapter["end"])
            body = text.extract(source, first, last)
            if body.strip():
                yield _passage(book, "pdf", chapter, first, "", (first, last), body)


def _passage(book, kind, chapter, n, title, pages, body, anchor=None) -> dict:
    return {
        "_id": f"{book['id']}:{kind}:{chapter['n']}:{n}",
        "book_id": book["id"],
        "kind": kind,
        "chapter_n": chapter["n"],
        "chapter_title": chapter.get("title_es") or chapter["title"],
        "title": title,
        "pages": list(pages),
        "anchor": anchor,
        "text": body,
    }
