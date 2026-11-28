import pytest
from conftest import build_pdf

from booklab import library, paths, render

TOC = [(1, "Pointers", 1), (2, "Addresses", 1), (2, "Arithmetic", 2)]


@pytest.fixture
def book(books_dir):
    book = library.import_book(build_pdf(2, TOC), "c.pdf")
    library.select(book, {1})
    return book


def test_code_blocks_are_highlighted():
    html = render.to_html("```c\nint x = 0;\n```")
    assert '<code class="language-c">' in html
    assert '<span class="kt">int</span>' in html


def test_unknown_languages_are_escaped_as_plain_text():
    assert "&lt;tag&gt;" in render.to_html("```nothing\n<tag>\n```")


def test_tables_and_added_notes_are_rendered():
    html = render.to_html("| a | b |\n|---|---|\n| 1 | 2 |\n\n> Añadido")
    assert "<table>" in html and "<blockquote>" in html


def test_chapters_carry_anchors_html_and_reading_minutes(book):
    paths.write_text(paths.section(book["id"], 1, 1), "## Direcciones\n\n" + "palabra " * 250)
    chapter = render.chapters(book)[0]
    assert [s["anchor"] for s in chapter["sections"]] == ["c1-s1", "c1-s2"]
    assert [s["title"] for s in chapter["sections"]] == ["Direcciones", "Arithmetic"]
    assert chapter["sections"][0]["html"].startswith("<h2>Direcciones</h2>")
    assert chapter["minutes"] == 2


def test_exports_keep_only_converted_sections(book):
    assert render.chapters(book, ready_only=True) == []
    paths.write_text(paths.section(book["id"], 1, 2), "## Aritmética")
    sections = render.chapters(book, ready_only=True)[0]["sections"]
    assert [s["title"] for s in sections] == ["Aritmética"]


def test_the_export_embeds_the_ready_chapters_in_the_compiled_reader(book, tmp_path, monkeypatch):
    template = tmp_path / "export.html"
    template.write_text('<script id="book" type="application/json">__BOOK__</script>')
    monkeypatch.setattr(render, "EXPORT_TEMPLATE", template)
    paths.write_text(paths.section(book["id"], 1, 1), "## Hola </script> adiós")
    html = render.export_html(book)
    assert "__BOOK__" not in html
    assert html.count("</script>") == 1
    assert '"anchor": "c1-s1"' in html
