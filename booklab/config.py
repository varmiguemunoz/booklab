"""Settings read from the environment. `flask run` loads them from the .env file."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = ROOT / os.environ.get("BOOKS_DIR", "books")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-6.2-sol")
REASONING_EFFORT = os.environ.get("OPENAI_REASONING_EFFORT", "")
MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017/?directConnection=true")
MONGODB_DB = os.environ.get("MONGODB_DB", "booklab")
TUTOR_MODEL = os.environ.get("TUTOR_MODEL", "gpt-6.2-astra")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-3-large")
EMBEDDING_DIMENSIONS = int(os.environ.get("EMBEDDING_DIMENSIONS", "3072"))
