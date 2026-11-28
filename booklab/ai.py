"""The three model tasks: pick chapters, convert a section, write a chapter's closing."""

import json

import openai

from booklab import config, paths, text, usage

PROMPTS = config.ROOT / "prompts"
SAMPLE_CHARS = 600
PAGES_PER_CALL = 3  # small parts leave the model room to explain instead of compressing
TAIL_CHARS = 1500


class AIError(Exception):
    """A model call failed. The message is written for the reader."""


def suggest_chapters(book: dict, goal: str) -> list[dict]:
    briefs = [_chapter_brief(book, chapter) for chapter in book["chapters"]]
    request = f"Goal: {goal}\nBook: {book['title']}, {book['author']}\n\n" + "\n\n".join(briefs)
    schema = json.loads((PROMPTS / "picks.schema.json").read_text())
    return json.loads(_ask("suggest", request, book["id"], schema))["chapters"]


def convert_section(book: dict, chapter: dict, section: dict, previous_text: str) -> str:
    parts = []
    for first in range(section["start"], section["end"] + 1, PAGES_PER_CALL):
        last = min(first + PAGES_PER_CALL - 1, section["end"])
        source = text.extract(paths.source(book["id"]), first, last)
        before = (parts[-1] if parts else previous_text)[-TAIL_CHARS:]
        request = _convert_request(book, chapter, section, source, before, first_part=not parts)
        parts.append(_ask("convert", request, book["id"]))
    return "\n\n".join(parts)


def wrap_chapter(book: dict, chapter: dict, chapter_text: str) -> str:
    request = f"Chapter {chapter['n']}: {chapter['title']}\n\n{chapter_text}"
    return _ask("wrap", request, book["id"])


def _convert_request(book, chapter, section, source, before, first_part) -> str:
    outline = "\n".join(f"{part['n']}. {part['title']}" for part in chapter["sections"])
    part = "the first part" if first_part else "a continuation (do not repeat the section title)"
    opening = " It is the first section of the chapter." if section["n"] == 1 else ""
    return (
        f"Reader's goal: {book['goal']}\nBook: {book['title']}\n"
        f"Chapter {chapter['n']}: {chapter['title']}\nSections:\n{outline}\n\n"
        f"Convert section {section['n']}: {section['title']}. This is {part}.{opening}\n"
        f"Text already converted just before this part:\n{before or '(none)'}\n\n"
        f"--- SOURCE ---\n{source}"
    )


def _chapter_brief(book: dict, chapter: dict) -> str:
    sample = text.extract(paths.source(book["id"]), chapter["start"], chapter["start"])
    pages = f"pages {chapter['start']}-{chapter['end']}"
    return f"[{chapter['n']}] {chapter['title']} ({pages})\n{sample[:SAMPLE_CHARS]}"


def _ask(prompt: str, request: str, book_id: str, schema: dict | None = None) -> str:
    options = {"instructions": (PROMPTS / f"{prompt}.md").read_text(), "input": request}
    if schema:
        answer_format = {"type": "json_schema", "name": "answer", "schema": schema, "strict": True}
        options["text"] = {"format": answer_format}
    if config.REASONING_EFFORT:
        options["reasoning"] = {"effort": config.REASONING_EFFORT}
    try:
        response = openai.OpenAI().responses.create(model=config.OPENAI_MODEL, **options)
    except openai.OpenAIError as error:
        raise AIError(_explain(error)) from error
    usage.record(book_id, prompt, config.OPENAI_MODEL, response.usage)
    return response.output_text


def _explain(error: openai.OpenAIError) -> str:
    if isinstance(error, openai.AuthenticationError) or "api_key" in str(error):
        return "Falta OPENAI_API_KEY en el archivo .env o no es válida."
    return f"OpenAI respondió con un error: {error}"
