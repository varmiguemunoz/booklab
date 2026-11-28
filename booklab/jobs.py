"""Background queue that converts the selected chapters, one section at a time."""

import queue
import threading

from booklab import conversion, library

_pending: queue.Queue = queue.Queue()
_states: dict[str, dict] = {}


def start() -> None:
    threading.Thread(target=_work, daemon=True).start()


def enqueue(book: dict, only: int | None = None) -> None:
    state = state_of(book["id"])
    state["error"] = None
    by_relevance = sorted(library.selected_chapters(book), key=lambda c: -c["relevance"])
    for chapter in by_relevance:
        wanted = only is None or chapter["n"] == only
        if wanted and not chapter.get("paused") and chapter["n"] not in state["queued"]:
            state["queued"].add(chapter["n"])
            _pending.put((book["id"], chapter["n"]))


def report(book: dict) -> dict:
    state = state_of(book["id"])
    chapters = []
    for chapter in library.selected_chapters(book):
        done, total = library.chapter_progress(book["id"], chapter)
        phase = _phase(state, chapter, done == total)
        chapters.append({"n": chapter["n"], "done": done, "total": total, "phase": phase})
    return {"chapters": chapters, "current": state["current"], "error": state["error"]}


def _work() -> None:
    while True:
        book_id, chapter_n = _pending.get()
        state = state_of(book_id)
        if chapter_n in state["queued"]:  # a paused or removed chapter is skipped
            _run(book_id, chapter_n, state)


def _run(book_id: str, chapter_n: int, state: dict) -> None:
    try:
        book = library.load(book_id)
        chapter = next(chapter for chapter in book["chapters"] if chapter["n"] == chapter_n)
        conversion.process_chapter(
            book,
            chapter,
            on_section=lambda section_n: state.update(
                current={"chapter": chapter_n, "section": section_n}
            ),
            keep_going=lambda: chapter_n in state["queued"],
        )
    except Exception as error:  # one failed chapter must never stop the queue
        state["error"] = f"Capítulo {chapter_n}: {error}"
    finally:
        state["queued"].discard(chapter_n)
        state["current"] = None


def state_of(book_id: str) -> dict:
    return _states.setdefault(book_id, {"queued": set(), "current": None, "error": None})


def _phase(state: dict, chapter: dict, complete: bool) -> str:
    if chapter.get("paused"):
        return "paused"
    if state["current"] and state["current"]["chapter"] == chapter["n"]:
        return "running"
    if chapter["n"] in state["queued"]:
        return "queued"
    return "done" if complete else "idle"
