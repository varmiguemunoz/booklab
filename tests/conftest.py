"""Shared fixtures: synthetic PDFs built in memory and an isolated books folder."""

import pymupdf
import pytest

from booklab import config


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
