"""Tokens used by every model call, and what they cost according to pricing.json."""

import json
from collections import defaultdict
from datetime import UTC, datetime

from booklab import config

PRICING_FILE = config.ROOT / "pricing.json"
TOKENS_PER_PRICE = 1_000_000


def record(book_id: str, task: str, model: str, tokens) -> None:
    cached = tokens.input_tokens_details.cached_tokens
    record_counts(book_id, task, model, tokens.input_tokens, cached, tokens.output_tokens)


def record_counts(book_id, task, model, input_tokens, cached=0, output=0) -> dict:
    """Appends one model call to the ledger and returns it with its cost."""
    entry = {
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "book": book_id,
        "task": task,
        "model": model,
        "input": input_tokens,
        "cached": cached,
        "output": output,
    }
    config.BOOKS_DIR.mkdir(parents=True, exist_ok=True)
    with _ledger().open("a") as ledger:
        ledger.write(json.dumps(entry) + "\n")
    return {**entry, "usd": _cost(entry, json.loads(PRICING_FILE.read_text()))}


def summary() -> dict:
    pricing = json.loads(PRICING_FILE.read_text())
    entries = _entries()
    by_task, by_book = defaultdict(list), defaultdict(list)
    for entry in entries:
        by_task[entry["task"]].append(entry)
        by_book[entry["book"]].append(entry)
    return {
        "since": entries[0]["at"] if entries else None,
        "prices_checked": pricing["checked"],
        "unpriced_models": sorted({e["model"] for e in entries} - pricing["models"].keys()),
        "total": _totals(entries, pricing),
        "by_task": {task: _totals(group, pricing) for task, group in by_task.items()},
        "by_book": {book: _totals(group, pricing) for book, group in by_book.items()},
    }


def _totals(entries: list[dict], pricing: dict) -> dict:
    return {
        "input": sum(entry["input"] for entry in entries),
        "cached": sum(entry["cached"] for entry in entries),
        "output": sum(entry["output"] for entry in entries),
        "usd": round(sum(_cost(entry, pricing) for entry in entries), 4),
    }


def _cost(entry: dict, pricing: dict) -> float:
    price = pricing["models"].get(entry["model"])
    if not price:
        return 0.0
    uncached = entry["input"] - entry["cached"]
    dollars = (
        uncached * price["input"]
        + entry["cached"] * price["cached_input"]
        + entry["output"] * price["output"]
    )
    return dollars / TOKENS_PER_PRICE


def _entries() -> list[dict]:
    lines = _ledger().read_text().splitlines() if _ledger().exists() else []
    return [json.loads(line) for line in lines if line]


def _ledger():
    return config.BOOKS_DIR / "usage.jsonl"
