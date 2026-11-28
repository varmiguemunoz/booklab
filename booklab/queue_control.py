"""Pause, resume and cancel chapters of the conversion queue."""

from booklab import jobs, library


def pause(book: dict, chapter_n: int) -> None:
    """A running chapter stops after its current section; what is converted is kept."""
    queued = jobs.state_of(book["id"])["queued"]
    if chapter_n in queued:
        queued.discard(chapter_n)
        _set_paused(book, chapter_n, True)


def resume(book: dict, chapter_n: int) -> None:
    _set_paused(book, chapter_n, False)
    jobs.enqueue(book, only=chapter_n)


def remove(book: dict, chapter_n: int) -> None:
    jobs.state_of(book["id"])["queued"].discard(chapter_n)
    _set_paused(book, chapter_n, False)


def _set_paused(book: dict, chapter_n: int, paused: bool) -> None:
    for chapter in book["chapters"]:
        if chapter["n"] == chapter_n:
            chapter["paused"] = paused
    library.save(book)
