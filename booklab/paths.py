"""Where each file of a book lives inside books/, and how files are written safely."""

import os
import re
from pathlib import Path

from booklab import config

VALID_ID = re.compile(r"[a-z0-9-]+")


def book_dir(book_id: str) -> Path:
    if not VALID_ID.fullmatch(book_id):
        raise FileNotFoundError(book_id)
    return config.BOOKS_DIR / book_id


def book_json(book_id: str) -> Path:
    return book_dir(book_id) / "book.json"


def source(book_id: str) -> Path:
    return book_dir(book_id) / "source.pdf"


def cover(book_id: str) -> Path:
    return book_dir(book_id) / "cover.png"


def section(book_id: str, chapter_n: int, section_n: int) -> Path:
    return book_dir(book_id) / "chapters" / f"{chapter_n:02d}" / f"{section_n:02d}.md"


def wrap(book_id: str, chapter_n: int) -> Path:
    return book_dir(book_id) / "chapters" / f"{chapter_n:02d}" / "wrap.md"


def write_text(path: Path, text: str) -> None:
    """Write through a temporary file so a crash never leaves half a file behind."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text)
    os.replace(temporary, path)
