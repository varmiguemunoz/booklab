"""Converted sections from Markdown to HTML, and the self-contained export of a book."""

import json
import math
import re

from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

from booklab import config, library, paths

EXPORT_TEMPLATE = config.ROOT / "web" / "dist-export" / "export.html"
WORDS_PER_MINUTE = 200


def chapters(book: dict, ready_only: bool = False) -> list[dict]:
    built = [_chapter(book["id"], chapter) for chapter in library.selected_chapters(book)]
    if not ready_only:
        return built
    for chapter in built:
        chapter["sections"] = [section for section in chapter["sections"] if section["html"]]
    return [chapter for chapter in built if chapter["sections"]]


def to_html(markdown_text: str) -> str:
    return _markdown.render(markdown_text)


def export_html(book: dict) -> str:
    if not EXPORT_TEMPLATE.exists():
        raise FileNotFoundError("Falta compilar la interfaz: ejecuta make build.")
    data = {"book": book, "chapters": chapters(book, ready_only=True)}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return EXPORT_TEMPLATE.read_text().replace("__BOOK__", payload, 1)


def _chapter(book_id: str, chapter: dict) -> dict:
    sections, words = [], 0
    for section in chapter["sections"]:
        markdown_text = _read(paths.section(book_id, chapter["n"], section["n"]))
        words += len(markdown_text.split())
        anchor = f"c{chapter['n']}-s{section['n']}"
        title = _first_heading(markdown_text) or section["title"]
        html = to_html(markdown_text)
        sections.append({**section, "title": title, "anchor": anchor, "html": html})
    wrap = to_html(_read(paths.wrap(book_id, chapter["n"])))
    minutes = math.ceil(words / WORDS_PER_MINUTE)
    return {**chapter, "sections": sections, "wrap": wrap, "minutes": minutes}


def _first_heading(markdown_text: str) -> str | None:
    match = re.search(r"^## (.+)$", markdown_text, re.MULTILINE)
    return match.group(1).strip() if match else None


def _read(path) -> str:
    return path.read_text() if path.exists() else ""


def _highlight(code: str, language: str, _attributes: str) -> str:
    try:
        return highlight(code, get_lexer_by_name(language), HtmlFormatter(nowrap=True))
    except ClassNotFound:
        return ""  # markdown-it then escapes the code as plain text


_markdown = MarkdownIt("commonmark", {"html": False, "highlight": _highlight}).enable("table")
