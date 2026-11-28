"""Converted sections from Markdown to HTML, and the assets that make an export self-contained."""

import base64
import math
import re

from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

from booklab import config, library, paths

STATIC = config.ROOT / "static"
WORDS_PER_MINUTE = 200
READER_CSS = ["fonts.css", "tokens.css", "reader.css", "content.css", "code.css"]


def chapters(book: dict, ready_only: bool = False) -> list[dict]:
    built = [_chapter(book["id"], chapter) for chapter in library.selected_chapters(book)]
    if not ready_only:
        return built
    for chapter in built:
        chapter["sections"] = [section for section in chapter["sections"] if section["html"]]
    return [chapter for chapter in built if chapter["sections"]]


def to_html(markdown_text: str) -> str:
    return _markdown.render(markdown_text)


def inline_assets() -> dict:
    css = "\n".join((STATIC / "css" / name).read_text() for name in READER_CSS)
    return {
        "css": re.sub(r"url\(/static/fonts/([\w-]+\.woff2)\)", _font_url, css),
        "js": (STATIC / "js" / "reader.js").read_text(),
        "logo": _data_url(STATIC / "img" / "logo.webp", "image/webp"),
    }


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


def _font_url(match: re.Match) -> str:
    return f"url({_data_url(STATIC / 'fonts' / match.group(1), 'font/woff2')})"


def _data_url(path, mime_type: str) -> str:
    return f"data:{mime_type};base64,{base64.b64encode(path.read_bytes()).decode()}"


_markdown = MarkdownIt("commonmark", {"html": False, "highlight": _highlight}).enable("table")
