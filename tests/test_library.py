import pytest
from conftest import build_pdf, write_body

from booklab import library, paths

TOC = [(1, "Basics", 1), (1, "Pointers", 3), (2, "Addresses", 3), (2, "Arithmetic", 4)]


@pytest.fixture
def book(books_dir):
    return library.import_book(build_pdf(5, TOC, write=write_body), "Learn C (2nd ed).pdf")


def test_importing_stores_source_cover_and_book(book):
    assert book["id"].startswith("learn-c-2nd-ed-")
    assert paths.source(book["id"]).exists()
    assert paths.cover(book["id"]).exists()
    assert library.load(book["id"])["title"] == "Learn C (2nd ed)"


def test_importing_the_same_pdf_again_keeps_the_existing_book(book):
    book["goal"] = "dominar punteros"
    library.save(book)
    again = library.import_book(paths.source(book["id"]).read_bytes(), "other name.pdf")
    assert again["goal"] == "dominar punteros"


def test_an_invalid_pdf_creates_nothing(books_dir):
    with pytest.raises(ValueError):
        library.import_book(b"not a pdf", "notes.pdf")
    assert not books_dir.exists() or not any(books_dir.iterdir())


def test_ids_cannot_escape_the_books_folder(books_dir):
    with pytest.raises(FileNotFoundError):
        library.load("../secrets")


def test_picks_rate_and_select_chapters_and_store_the_goal(book):
    picks = [{"n": 2, "title_es": "Punteros", "relevance": 5, "why": "Aporta: x", "selected": True}]
    library.apply_picks(book, "dominar punteros", picks)
    assert [c["title_es"] for c in book["chapters"]] == ["", "Punteros"]
    assert [(c["relevance"], c["selected"]) for c in book["chapters"]] == [(0, False), (5, True)]
    assert book["goal"] == "dominar punteros"


def test_progress_counts_converted_sections_of_selected_chapters(book):
    library.select(book, {2})
    paths.write_text(paths.section(book["id"], 2, 1), "# Direcciones")
    assert library.chapter_progress(book["id"], book["chapters"][1]) == (1, 2)
    assert library.progress(book) == 50


def test_the_library_lists_books_with_their_progress(book):
    assert [(b["id"], b["progress"]) for b in library.all_books()] == [(book["id"], 0)]


def test_writing_a_file_leaves_no_temporary_file_behind(tmp_path):
    target = tmp_path / "chapters" / "01.md"
    paths.write_text(target, "hola")
    assert target.read_text() == "hola"
    assert [file.name for file in target.parent.iterdir()] == ["01.md"]
