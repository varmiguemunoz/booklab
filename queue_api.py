"""JSON routes under /api that start, pause, resume and cancel the conversion of chapters."""

from flask import Blueprint, request

from booklab import jobs, library, paths, queue_control

queue_api = Blueprint("queue_api", __name__, url_prefix="/api")


@queue_api.post("/books/<book_id>/process")
def process(book_id: str):
    book = library.load(book_id)
    library.select(book, set(request.json["chapters"]))
    library.save(book)
    jobs.enqueue(book)
    return jobs.report(book)


@queue_api.post("/books/<book_id>/chapters/<int:chapter_n>/regenerate")
def regenerate(book_id: str, chapter_n: int):
    book = library.load(book_id)
    paths.remove_chapter_files(book_id, chapter_n)
    jobs.enqueue(book, only=chapter_n)
    return jobs.report(book)


@queue_api.post("/books/<book_id>/chapters/<int:chapter_n>/pause")
def pause(book_id: str, chapter_n: int):
    book = library.load(book_id)
    queue_control.pause(book, chapter_n)
    return jobs.report(book)


@queue_api.post("/books/<book_id>/chapters/<int:chapter_n>/resume")
def resume(book_id: str, chapter_n: int):
    book = library.load(book_id)
    queue_control.resume(book, chapter_n)
    return jobs.report(book)


@queue_api.delete("/books/<book_id>/chapters/<int:chapter_n>/queue")
def remove(book_id: str, chapter_n: int):
    book = library.load(book_id)
    queue_control.remove(book, chapter_n)
    return jobs.report(book)


@queue_api.get("/books/<book_id>/status")
def status(book_id: str):
    return jobs.report(library.load(book_id))
