"""Shared fixtures: synthetic PDFs built in memory and an isolated books folder."""

import pymupdf
import pytest

from booklab import config, jobs, library


def build_pdf(pages: int, toc=(), metadata=None, write=None) -> bytes:
    """Write `write(page, number)` on every page, then attach the outline."""
    doc = pymupdf.open()
    for number in range(1, pages + 1):
        page = doc.new_page()
        if write:
            write(page, number)
    doc.set_toc([list(entry) for entry in toc])
    doc.set_metadata(metadata or {})
    return doc.tobytes()


def write_body(page, number: int) -> None:
    page.insert_text((72, 100), f"Body text of page {number}.", fontname="helv", fontsize=11)


@pytest.fixture
def books_dir(tmp_path, monkeypatch):
    folder = tmp_path / "books"
    monkeypatch.setattr(config, "BOOKS_DIR", folder)
    return folder


@pytest.fixture(autouse=True)
def fresh_jobs(monkeypatch):
    monkeypatch.setattr(jobs, "_states", {})


@pytest.fixture
def queued_items(monkeypatch):
    items = []
    monkeypatch.setattr(jobs._pending, "put", items.append)
    return items


@pytest.fixture
def book(books_dir):
    """A three-section chapter 1 that is selected, ready to be converted."""
    toc = [(1, "Pointers", 1), (2, "Addresses", 1), (2, "Arithmetic", 2), (2, "Arrays", 3)]
    book = library.import_book(build_pdf(3, toc), "c.pdf")
    library.select(book, {1})
    library.save(book)
    return book
