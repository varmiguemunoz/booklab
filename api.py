"""JSON routes under /api. Each one only turns a request into calls to the booklab modules."""

from flask import Blueprint, request, send_file

from booklab import ai, library, paths, render, usage

api = Blueprint("api", __name__, url_prefix="/api")


@api.get("/books")
def list_books():
    return library.all_books()


@api.post("/books")
def import_book():
    upload = request.files["pdf"]
    try:
        return library.import_book(upload.read(), upload.filename or "libro.pdf"), 201
    except ValueError as error:
        return {"error": str(error)}, 400


@api.get("/books/<book_id>")
def get_book(book_id: str):
    return library.load(book_id)


@api.post("/books/<book_id>/suggest")
def suggest(book_id: str):
    book = library.load(book_id)
    goal = request.json["goal"].strip()
    library.apply_picks(book, goal, ai.suggest_chapters(book, goal))
    library.save(book)
    return book


@api.get("/books/<book_id>/cover")
def cover(book_id: str):
    return send_file(paths.cover(book_id))


@api.get("/books/<book_id>/chapters")
def chapters(book_id: str):
    return render.chapters(library.load(book_id))


@api.get("/books/<book_id>/export")
def export(book_id: str):
    html = render.export_html(library.load(book_id))
    return html, {"Content-Disposition": f'attachment; filename="{book_id}.html"'}


@api.get("/usage")
def spending():
    return usage.summary()
