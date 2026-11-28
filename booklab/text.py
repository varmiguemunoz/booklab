"""Clean text of a page range of the stored PDF, with code blocks fenced for the model."""

import re
from collections import Counter
from collections.abc import Iterable
from itertools import groupby
from pathlib import Path
from typing import NamedTuple

import pymupdf

MONOSPACED_FLAG = 8
MONOSPACED_FONTS = ("mono", "courier", "code", "consol")
CHAR_WIDTH = 0.6  # width of a monospaced character, as a share of the font size
EDGE_BAND = 0.08  # top and bottom share of the page where running heads live


class Line(NamedTuple):
    text: str
    is_code: bool
    x: float
    size: float
    on_edge: bool


def extract(pdf_path: Path, first_page: int, last_page: int) -> str:
    with pymupdf.open(pdf_path) as doc:
        pages = [_lines(doc[number - 1]) for number in range(first_page, last_page + 1)]
    running_heads = _running_heads(pages)
    lines = [line for page in pages for line in page if not _is_noise(line, running_heads)]
    groups = groupby(lines, key=lambda line: line.is_code)
    return "\n\n".join(_code(group) if is_code else _prose(group) for is_code, group in groups)


def _lines(page: pymupdf.Page) -> list[Line]:
    height = page.rect.height
    lines = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"] == 1:
            lines.append(Line(f"[Figura en pág. {page.number + 1}]", False, 0, 0, False))
        for line in block.get("lines", []):
            spans = [span for span in line["spans"] if span["text"].strip()]
            if spans:
                text = "".join(span["text"] for span in line["spans"]).rstrip()
                x, top, _, bottom = line["bbox"]
                on_edge = bottom < height * EDGE_BAND or top > height * (1 - EDGE_BAND)
                is_code = all(_is_monospaced(span) for span in spans)
                lines.append(Line(text, is_code, x, spans[0]["size"], on_edge))
    return lines


def _is_monospaced(span: dict) -> bool:
    font = span["font"].lower()
    return bool(span["flags"] & MONOSPACED_FLAG) or any(name in font for name in MONOSPACED_FONTS)


def _running_heads(pages: list[list[Line]]) -> set[str]:
    on_edges = [{_key(line) for line in page if line.on_edge} for page in pages]
    counts = Counter(key for keys in on_edges for key in keys)
    return {key for key, count in counts.items() if count > len(pages) / 2}


def _key(line: Line) -> str:
    return re.sub(r"\d+", "", line.text).strip().lower()


def _is_noise(line: Line, running_heads: set[str]) -> bool:
    return line.on_edge and (line.text.strip().isdigit() or _key(line) in running_heads)


def _code(lines: Iterable[Line]) -> str:
    lines = list(lines)
    left = min(line.x for line in lines)
    rows = [" " * round((line.x - left) / (line.size * CHAR_WIDTH)) + line.text for line in lines]
    return "```\n" + "\n".join(rows) + "\n```"


def _prose(lines: Iterable[Line]) -> str:
    text = "\n".join(line.text.strip() for line in lines)
    return re.sub(r"(\w)-\n(\w)", r"\1\2", text)
