from conftest import build_pdf, write_body

from booklab import library, paths
from booklab.tutor import passages

TOC = [(1, "Pointers", 1), (2, "Addresses", 1), (2, "Arithmetic", 2), (1, "Arrays", 3)]


def imported(books_dir):
    return library.import_book(build_pdf(4, TOC, write=write_body), "c.pdf")


def test_converted_sections_become_study_passages_with_their_reader_anchor(books_dir):
    book = imported(books_dir)
    paths.write_text(paths.section(book["id"], 1, 2), "## Aritmética\n\nSumar a un puntero.")
    found = list(passages.study(book))
    assert [p["title"] for p in found] == ["Aritmética"]
    assert found[0]["anchor"] == "c1-s2"
    assert found[0]["kind"] == "study"


def test_the_original_pdf_is_read_two_pages_at_a_time_within_each_chapter(books_dir):
    found = list(passages.original(imported(books_dir)))
    assert [p["pages"] for p in found] == [[1, 2], [3, 4]]
    assert "Body text of page 2." in found[0]["text"]


def test_chunks_carry_their_headings_and_keep_their_hash_while_the_text_stays(books_dir):
    passage = next(passages.original(imported(books_dir)))
    first, again = passages.chunks_of(passage), passages.chunks_of(passage)
    assert first[0]["text"].startswith("Pointers\n")
    assert [c["hash"] for c in first] == [c["hash"] for c in again]
    changed = passages.chunks_of({**passage, "text": passage["text"] + " More."})
    assert changed[-1]["hash"] != first[-1]["hash"]


def test_long_passages_are_cut_into_overlapping_chunks(books_dir):
    passage = {**next(passages.original(imported(books_dir))), "text": "palabra " * 600}
    chunks = passages.chunks_of(passage)
    assert len(chunks) > 3
    assert all(len(chunk["text"]) <= passages.CHUNK_CHARS + 40 for chunk in chunks)
