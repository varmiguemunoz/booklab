import pytest
from conftest import build_pdf, write_body

from booklab import pdf


def chapter_spans(structure):
    return [(c["title"], c["start"], c["end"]) for c in structure["chapters"]]


def test_reads_title_author_and_page_count():
    data = build_pdf(3, metadata={"title": "Learn C", "author": "Ana Ruiz"}, write=write_body)
    structure = pdf.read_structure(data, fallback_title="learn-c")
    assert (structure["title"], structure["author"], structure["pages"]) == (
        "Learn C",
        "Ana Ruiz",
        3,
    )
    assert structure["scanned"] is False


def test_uses_the_file_name_when_the_pdf_has_no_title():
    assert pdf.read_structure(build_pdf(1), fallback_title="my book")["title"] == "my book"


def test_each_chapter_ends_where_the_next_one_starts():
    toc = [(1, "Intro", 1), (1, "Pointers", 4), (1, "Memory", 9)]
    structure = pdf.read_structure(build_pdf(12, toc), "x")
    assert chapter_spans(structure) == [("Intro", 1, 3), ("Pointers", 4, 8), ("Memory", 9, 12)]


def test_sections_come_from_the_next_level_and_keep_leading_pages():
    toc = [(1, "Pointers", 1), (2, "Basics", 2), (2, "Arithmetic", 4)]
    chapter = pdf.read_structure(build_pdf(6, toc), "x")["chapters"][0]
    spans = [(s["title"], s["start"], s["end"]) for s in chapter["sections"]]
    assert spans == [("Introducción", 1, 1), ("Basics", 2, 3), ("Arithmetic", 4, 6)]


def test_books_split_in_parts_use_the_second_level_as_chapters():
    toc = [
        (1, "Part I", 1), (2, "Types", 2), (2, "Pointers", 4), (2, "Arrays", 6),
        (1, "Part II", 8), (2, "IO", 9), (2, "Files", 11),
    ]  # fmt: skip
    structure = pdf.read_structure(build_pdf(12, toc), "x")
    assert chapter_spans(structure) == [
        ("Types", 2, 3), ("Pointers", 4, 5), ("Arrays", 6, 8), ("IO", 9, 10), ("Files", 11, 12),
    ]  # fmt: skip


def test_a_chapter_without_subsections_is_split_in_blocks_of_six_pages():
    chapter = pdf.read_structure(build_pdf(14, [(1, "Long", 1)]), "x")["chapters"][0]
    assert [(s["start"], s["end"]) for s in chapter["sections"]] == [(1, 6), (7, 12), (13, 14)]
    assert (chapter["selected"], chapter["relevance"], chapter["why"]) == (False, 0, "")


def test_a_pdf_without_outline_is_split_in_blocks_of_twenty_pages():
    structure = pdf.read_structure(build_pdf(45), "x")
    assert chapter_spans(structure) == [
        ("Páginas 1–20", 1, 20),
        ("Páginas 21–40", 21, 40),
        ("Páginas 41–45", 41, 45),
    ]


def test_pages_without_text_mark_the_book_as_scanned():
    assert pdf.read_structure(build_pdf(2), "x")["scanned"] is True


def test_rejects_files_that_are_not_pdfs():
    with pytest.raises(ValueError):
        pdf.read_structure(b"just some text", "x")


def test_the_cover_is_the_first_page_as_png():
    assert pdf.cover_png(build_pdf(2)).startswith(b"\x89PNG")
