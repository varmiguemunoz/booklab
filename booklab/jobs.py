"""Background queue that converts the selected chapters, one section at a time."""

import queue
import threading

from booklab import ai, library, paths

_pending: queue.Queue = queue.Queue()
_states: dict[str, dict] = {}


def start() -> None:
    threading.Thread(target=_work, daemon=True).start()


def enqueue(book: dict, only: int | None = None) -> None:
    state = _state(book["id"])
    state["error"] = None
    by_relevance = sorted(library.selected_chapters(book), key=lambda c: -c["relevance"])
    for chapter in by_relevance:
        wanted = only is None or chapter["n"] == only
        if wanted and chapter["n"] not in state["queued"]:
            state["queued"].add(chapter["n"])
            _pending.put((book["id"], chapter["n"]))


def report(book: dict) -> dict:
    state = _state(book["id"])
    chapters = []
    for chapter in library.selected_chapters(book):
        done, total = library.chapter_progress(book["id"], chapter)
        phase = _phase(state, chapter["n"], done == total)
        chapters.append({"n": chapter["n"], "done": done, "total": total, "phase": phase})
    return {"chapters": chapters, "current": state["current"], "error": state["error"]}


def process_chapter(book: dict, chapter: dict, convert=ai.convert_section, wrap=ai.wrap_chapter):
    converted = []
    for section in chapter["sections"]:
        path = paths.section(book["id"], chapter["n"], section["n"])
        if not path.exists():
            _state(book["id"])["current"] = {"chapter": chapter["n"], "section": section["n"]}
            previous_text = converted[-1] if converted else ""
            paths.write_text(path, convert(book, chapter, section, previous_text))
        converted.append(path.read_text())
    wrap_path = paths.wrap(book["id"], chapter["n"])
    if not wrap_path.exists():
        paths.write_text(wrap_path, wrap(book, chapter, "\n\n".join(converted)))


def _work() -> None:
    while True:
        book_id, chapter_n = _pending.get()
        state = _state(book_id)
        try:
            book = library.load(book_id)
            chapter = next(chapter for chapter in book["chapters"] if chapter["n"] == chapter_n)
            process_chapter(book, chapter)
        except Exception as error:  # one failed chapter must never stop the queue
            state["error"] = f"Capítulo {chapter_n}: {error}"
        finally:
            state["queued"].discard(chapter_n)
            state["current"] = None


def _state(book_id: str) -> dict:
    return _states.setdefault(book_id, {"queued": set(), "current": None, "error": None})


def _phase(state: dict, chapter_n: int, complete: bool) -> str:
    if state["current"] and state["current"]["chapter"] == chapter_n:
        return "running"
    if chapter_n in state["queued"]:
        return "queued"
    return "done" if complete else "idle"
