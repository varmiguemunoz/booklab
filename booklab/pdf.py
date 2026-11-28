"""Read a newly imported PDF: metadata, chapters with their sections, and cover."""

import pymupdf

PARTS_THRESHOLD = 5
CHAPTER_BLOCK = 20
SECTION_BLOCK = 6
SCANNED_PROBE = 10


def read_structure(pdf_bytes: bytes, fallback_title: str) -> dict:
    with _open(pdf_bytes) as doc:
        meta = doc.metadata or {}
        pages = doc.page_count
        toc = [(depth, title, page) for depth, title, page in doc.get_toc() if page > 0]
        probe = range(min(SCANNED_PROBE, pages))
        scanned = not any(doc[number].get_text().strip() for number in probe)
    return {
        "title": meta.get("title") or fallback_title,
        "author": meta.get("author") or "",
        "pages": pages,
        "scanned": scanned,
        "chapters": _chapters(toc, pages),
    }


def cover_png(pdf_bytes: bytes) -> bytes:
    with _open(pdf_bytes) as doc:
        return doc[0].get_pixmap(dpi=110).tobytes("png")


def _open(pdf_bytes: bytes) -> pymupdf.Document:
    try:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    except (pymupdf.FileDataError, pymupdf.EmptyFileError) as error:
        raise ValueError("El archivo no es un PDF válido.") from error
    if doc.needs_pass:
        raise ValueError("El PDF está protegido con contraseña.")
    return doc


def _chapters(toc: list, page_count: int) -> list[dict]:
    level = _chapter_level(toc)
    heads = [(page, title) for depth, title, page in toc if depth == level]
    subheads = [(page, title) for depth, title, page in toc if depth == level + 1]
    if not heads:
        heads = [(page, None) for page in range(1, page_count + 1, CHAPTER_BLOCK)]
    chapters = _ranges(heads, page_count)
    for chapter in chapters:
        start, end = chapter["start"], chapter["end"]
        inside = [(page, title) for page, title in subheads if start <= page <= end]
        sections = _sections(start, end, inside)
        chapter.update(relevance=0, why="", selected=False, sections=sections)
    return chapters


def _chapter_level(toc: list) -> int:
    top_entries = sum(1 for depth, _, _ in toc if depth == 1)
    second_entries = sum(1 for depth, _, _ in toc if depth == 2)
    split_in_parts = top_entries < PARTS_THRESHOLD <= second_entries
    return 2 if split_in_parts else 1


def _sections(start: int, end: int, heads: list) -> list[dict]:
    if not heads:
        heads = [(page, None) for page in range(start, end + 1, SECTION_BLOCK)]
    elif heads[0][0] > start:
        heads.insert(0, (start, "Introducción"))
    return _ranges(heads, end)


def _ranges(heads: list[tuple[int, str | None]], last_page: int) -> list[dict]:
    """Number each (page, title) head and give it the pages until the next head."""
    pages = [page for page, _ in heads]
    ends = [max(page, following - 1) for page, following in zip(pages, pages[1:])]
    ranges = []
    for n, ((start, title), end) in enumerate(zip(heads, [*ends, last_page]), start=1):
        label = title or f"Páginas {start}–{end}"
        ranges.append({"n": n, "title": label, "start": start, "end": end})
    return ranges
