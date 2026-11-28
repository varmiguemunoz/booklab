"""Settings read from the environment. `flask run` loads them from the .env file."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = ROOT / os.environ.get("BOOKS_DIR", "books")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-6.2-sol")
REASONING_EFFORT = os.environ.get("OPENAI_REASONING_EFFORT", "")
