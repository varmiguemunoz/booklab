"""Where each file of a book lives inside books/, and how files are written safely."""

import os
import re
import unicodedata
from pathlib import Path

from booklab import config

VALID_ID = re.compile(r"[a-z0-9-]+")


def new_book_id(title: str, digest: str) -> str:
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", plain).strip("-")[:40] or "libro"
    return f"{slug}-{digest}"


def book_dir(book_id: str) -> Path:
    if not VALID_ID.fullmatch(book_id):
        raise FileNotFoundError("Ese libro no existe.")
    return config.BOOKS_DIR / book_id


def book_json(book_id: str) -> Path:
    return book_dir(book_id) / "book.json"


def source(book_id: str) -> Path:
    return book_dir(book_id) / "source.pdf"


def cover(book_id: str) -> Path:
    return book_dir(book_id) / "cover.png"


def chapter_dir(book_id: str, chapter_n: int) -> Path:
    return book_dir(book_id) / "chapters" / f"{chapter_n:02d}"


def section(book_id: str, chapter_n: int, section_n: int) -> Path:
    return chapter_dir(book_id, chapter_n) / f"{section_n:02d}.md"


def wrap(book_id: str, chapter_n: int) -> Path:
    return chapter_dir(book_id, chapter_n) / "wrap.md"


def remove_chapter_files(book_id: str, chapter_n: int) -> None:
    for file in chapter_dir(book_id, chapter_n).glob("*.md"):
        file.unlink()


def write_text(path: Path, text: str) -> None:
    """Write through a temporary file so a crash never leaves half a file behind."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text)
    os.replace(temporary, path)
