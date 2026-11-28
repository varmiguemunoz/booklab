"""The books in the library: import, load, save, chapter selection and progress."""

import hashlib
import json
import os
from pathlib import Path

from booklab import config, paths, pdf, usage

UNRATED = {"title_es": "", "relevance": 0, "why": "", "selected": False}


def import_book(pdf_bytes: bytes, filename: str) -> dict:
    digest = hashlib.sha1(pdf_bytes).hexdigest()[:8]
    already_imported = next(config.BOOKS_DIR.glob(f"*-{digest}/book.json"), None)
    if already_imported:
        return json.loads(already_imported.read_text())
    title = Path(filename).stem
    book_id = paths.new_book_id(title, digest)
    book = {"id": book_id, "goal": "", **pdf.read_structure(pdf_bytes, fallback_title=title)}
    paths.book_dir(book_id).mkdir(parents=True, exist_ok=True)
    paths.source(book_id).write_bytes(pdf_bytes)
    paths.cover(book_id).write_bytes(pdf.cover_png(pdf_bytes))
    save(book)
    return book


def all_books() -> list[dict]:
    files = sorted(config.BOOKS_DIR.glob("*/book.json"), key=os.path.getmtime, reverse=True)
    spent = usage.summary()["by_book"]
    books = []
    for file in files:
        book = json.loads(file.read_text())
        cost = spent.get(book["id"], {}).get("usd", 0)
        books.append({**book, "progress": progress(book), "cost": cost})
    return books


def load(book_id: str) -> dict:
    file = paths.book_json(book_id)
    if not file.exists():
        raise FileNotFoundError("Ese libro no existe.")
    return json.loads(file.read_text())


def save(book: dict) -> None:
    paths.write_text(paths.book_json(book["id"]), json.dumps(book, ensure_ascii=False, indent=2))


def apply_picks(book: dict, goal: str, picks: list[dict]) -> None:
    picks_by_chapter = {pick["n"]: pick for pick in picks}
    for chapter in book["chapters"]:
        pick = picks_by_chapter.get(chapter["n"], UNRATED)
        chapter.update({field: pick.get(field, UNRATED[field]) for field in UNRATED})
    book["goal"] = goal


def select(book: dict, chapter_numbers: set[int]) -> None:
    for chapter in book["chapters"]:
        chapter["selected"] = chapter["n"] in chapter_numbers


def selected_chapters(book: dict) -> list[dict]:
    return [chapter for chapter in book["chapters"] if chapter["selected"]]


def chapter_progress(book_id: str, chapter: dict) -> tuple[int, int]:
    files = [paths.section(book_id, chapter["n"], section["n"]) for section in chapter["sections"]]
    return sum(file.exists() for file in files), len(files)


def progress(book: dict) -> int:
    counts = [chapter_progress(book["id"], chapter) for chapter in selected_chapters(book)]
    done = sum(done for done, _ in counts)
    total = sum(total for _, total in counts)
    return round(100 * done / total) if total else 0
