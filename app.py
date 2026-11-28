"""Starts BookLab: the JSON API, the background queue and the compiled interface."""

from flask import Flask, send_from_directory

from api import api
from booklab import ai, config, jobs, store
from queue_api import queue_api
from tutor_api import tutor_api

WEB_DIST = config.ROOT / "web" / "dist"

app = Flask(__name__, static_folder=None)
app.register_blueprint(api)
app.register_blueprint(queue_api)
app.register_blueprint(tutor_api)
app.register_error_handler(FileNotFoundError, lambda error: ({"error": str(error)}, 404))
app.register_error_handler(ai.AIError, lambda error: ({"error": str(error)}, 502))
app.register_error_handler(store.StoreError, lambda error: ({"error": str(error)}, 503))
jobs.start()


@app.get("/", defaults={"path": ""})
@app.get("/<path:path>")
def interface(path: str):
    if path.startswith("api/"):
        return {"error": "Esa ruta de la API no existe."}, 404
    if not (WEB_DIST / "index.html").exists():
        return "Falta compilar la interfaz: ejecuta make build.", 503
    is_file = (WEB_DIST / path).is_file()
    return send_from_directory(WEB_DIST, path if is_file else "index.html")
