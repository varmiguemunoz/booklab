"""The three model tasks: pick chapters, convert a section, write a chapter's closing."""

import json

import openai

from booklab import config, paths, text

PROMPTS = config.ROOT / "prompts"
SAMPLE_CHARS = 600


class AIError(Exception):
    """A model call failed. The message is written for the reader."""


def suggest_chapters(book: dict, goal: str) -> list[dict]:
    briefs = [_chapter_brief(book, chapter) for chapter in book["chapters"]]
    request = f"Goal: {goal}\nBook: {book['title']}, {book['author']}\n\n" + "\n\n".join(briefs)
    schema = json.loads((PROMPTS / "picks.schema.json").read_text())
    answer = _ask("suggest", request, schema)
    return json.loads(answer)["chapters"]


def convert_section(book: dict, chapter: dict, section: dict, previous_ending: str) -> str:
    source = text.extract(paths.source(book["id"]), section["start"], section["end"])
    outline = "\n".join(f"{part['n']}. {part['title']}" for part in chapter["sections"])
    request = (
        f"Reader's goal: {book['goal']}\nBook: {book['title']}\n"
        f"Chapter {chapter['n']}: {chapter['title']}\nSections:\n{outline}\n\n"
        f"Convert only section {section['n']}: {section['title']}\n"
        f"End of the previous section, already converted:\n{previous_ending or '(none)'}\n\n"
        f"--- SOURCE ---\n{source}"
    )
    return _ask("convert", request)


def wrap_chapter(book: dict, chapter: dict, chapter_text: str) -> str:
    return _ask("wrap", f"Chapter {chapter['n']}: {chapter['title']}\n\n{chapter_text}")


def _chapter_brief(book: dict, chapter: dict) -> str:
    sample = text.extract(paths.source(book["id"]), chapter["start"], chapter["start"])
    pages = f"pages {chapter['start']}-{chapter['end']}"
    return f"[{chapter['n']}] {chapter['title']} ({pages})\n{sample[:SAMPLE_CHARS]}"


def _ask(prompt: str, request: str, schema: dict | None = None) -> str:
    instructions = (PROMPTS / f"{prompt}.md").read_text()
    answer_format = {"type": "json_schema", "name": "answer", "schema": schema, "strict": True}
    options = {"text": {"format": answer_format}} if schema else {}
    try:
        client = openai.OpenAI()
        response = client.responses.create(
            model=config.OPENAI_MODEL, instructions=instructions, input=request, **options
        )
    except openai.OpenAIError as error:
        raise AIError(_explain(error)) from error
    print(f"[{prompt}] tokens in={response.usage.input_tokens} out={response.usage.output_tokens}")
    return response.output_text


def _explain(error: openai.OpenAIError) -> str:
    if isinstance(error, openai.AuthenticationError) or "api_key" in str(error):
        return "Falta OPENAI_API_KEY en el archivo .env o no es válida."
    return f"OpenAI respondió con un error: {error}"
