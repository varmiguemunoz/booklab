"""HTTP routes. Each route only turns a request into calls to the booklab modules."""

from flask import Flask, redirect, render_template, request, send_file, url_for

from booklab import ai, jobs, library, paths, render

app = Flask(__name__)
app.register_error_handler(FileNotFoundError, lambda _error: ("Ese libro no existe.", 404))
jobs.start()


@app.get("/")
def library_page():
    return render_template("library.html", books=library.all_books())


@app.post("/import")
def import_pdf():
    upload = request.files["pdf"]
    try:
        book = library.import_book(upload.read(), upload.filename or "libro.pdf")
    except ValueError as error:
        return render_template("library.html", books=library.all_books(), error=error), 400
    return redirect(url_for("book_page", book_id=book["id"]))


@app.get("/books/<book_id>")
def book_page(book_id: str):
    return _book_view(library.load(book_id))


@app.post("/books/<book_id>/suggest")
def suggest(book_id: str):
    book = library.load(book_id)
    goal = request.form["goal"].strip()
    try:
        library.apply_picks(book, goal, ai.suggest_chapters(book, goal))
    except ai.AIError as error:
        return _book_view({**book, "goal": goal}, error), 502
    library.save(book)
    return redirect(url_for("book_page", book_id=book_id))


@app.post("/books/<book_id>/process")
def process(book_id: str):
    book = library.load(book_id)
    library.select(book, {int(n) for n in request.form.getlist("chapter")})
    library.save(book)
    jobs.enqueue(book)
    return redirect(url_for("book_page", book_id=book_id))


@app.get("/books/<book_id>/status")
def status(book_id: str):
    return jobs.report(library.load(book_id))


@app.get("/books/<book_id>/cover")
def cover(book_id: str):
    return send_file(paths.cover(book_id))


@app.get("/books/<book_id>/read")
def read(book_id: str):
    book = library.load(book_id)
    return render_template("reader.html", book=book, chapters=render.chapters(book))


@app.get("/books/<book_id>/export")
def export(book_id: str):
    book = library.load(book_id)
    chapters, assets = render.chapters(book, ready_only=True), render.inline_assets()
    html = render_template("reader.html", book=book, chapters=chapters, inline=assets)
    return html, {"Content-Disposition": f'attachment; filename="{book_id}.html"'}


def _book_view(book: dict, error: Exception | None = None) -> str:
    return render_template("book.html", book=book, report=jobs.report(book), error=error)
