"""Converts one chapter section by section, picking up where the files left off."""

from booklab import ai, paths


def process_chapter(
    book: dict,
    chapter: dict,
    convert=ai.convert_section,
    wrap=ai.wrap_chapter,
    on_section=lambda section_n: None,
    keep_going=lambda: True,
) -> None:
    converted = []
    for section in chapter["sections"]:
        path = paths.section(book["id"], chapter["n"], section["n"])
        if not path.exists():
            if not keep_going():
                return
            on_section(section["n"])
            previous_text = converted[-1] if converted else ""
            paths.write_text(path, convert(book, chapter, section, previous_text))
        converted.append(path.read_text())
    wrap_path = paths.wrap(book["id"], chapter["n"])
    if not wrap_path.exists():
        paths.write_text(wrap_path, wrap(book, chapter, "\n\n".join(converted)))
