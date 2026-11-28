import pytest
from conftest import build_pdf

from booklab import jobs, library, paths

TOC = [(1, "Pointers", 1), (2, "Addresses", 1), (2, "Arithmetic", 2), (2, "Arrays", 3)]


@pytest.fixture
def book(books_dir):
    book = library.import_book(build_pdf(3, TOC), "c.pdf")
    library.select(book, {1})
    return book


def fake_convert(calls):
    def convert(book, chapter, section, previous_ending):
        calls.append((section["n"], previous_ending))
        return f"## Sección {section['n']}"

    return convert


def fake_wrap(texts):
    def wrap(book, chapter, chapter_text):
        texts.append(chapter_text)
        return "### Resumen"

    return wrap


def test_converts_only_the_sections_that_are_missing(book):
    paths.write_text(paths.section(book["id"], 1, 1), "## Ya convertida")
    calls = []
    jobs.process_chapter(book, book["chapters"][0], fake_convert(calls), fake_wrap([]))
    assert calls == [(2, "## Ya convertida"), (3, "## Sección 2")]


def test_the_wrap_is_written_from_the_whole_converted_chapter(book):
    texts = []
    jobs.process_chapter(book, book["chapters"][0], fake_convert([]), fake_wrap(texts))
    assert texts == ["## Sección 1\n\n## Sección 2\n\n## Sección 3"]
    assert paths.wrap(book["id"], 1).read_text() == "### Resumen"


def test_a_processed_chapter_is_not_converted_again(book):
    chapter = book["chapters"][0]
    jobs.process_chapter(book, chapter, fake_convert([]), fake_wrap([]))
    calls, texts = [], []
    jobs.process_chapter(book, chapter, fake_convert(calls), fake_wrap(texts))
    assert (calls, texts) == ([], [])


def test_the_report_shows_queued_and_finished_chapters(book):
    assert jobs.report(book)["chapters"] == [{"n": 1, "done": 0, "total": 3, "phase": "idle"}]
    jobs.enqueue(book)
    assert jobs.report(book)["chapters"][0]["phase"] == "queued"


def test_regenerating_queues_only_that_chapter(book, monkeypatch):
    queued = []
    monkeypatch.setattr("booklab.jobs._pending.put", queued.append)
    paths.write_text(paths.section(book["id"], 1, 1), "## Vieja")
    paths.remove_chapter_files(book["id"], 1)
    jobs.enqueue(book, only=1)
    assert queued == [(book["id"], 1)]
    assert not paths.section(book["id"], 1, 1).exists()
