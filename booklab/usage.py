"""Tokens used by every model call, and what they cost according to pricing.json."""

import json
from collections import defaultdict
from datetime import datetime, timezone

from booklab import config

PRICING_FILE = config.ROOT / "pricing.json"
TOKENS_PER_PRICE = 1_000_000


def record(book_id: str, task: str, model: str, tokens) -> None:
    entry = {
        "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "book": book_id,
        "task": task,
        "model": model,
        "input": tokens.input_tokens,
        "cached": tokens.input_tokens_details.cached_tokens,
        "output": tokens.output_tokens,
    }
    config.BOOKS_DIR.mkdir(parents=True, exist_ok=True)
    with _ledger().open("a") as ledger:
        ledger.write(json.dumps(entry) + "\n")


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
    if not _ledger().exists():
        return []
    return [json.loads(line) for line in _ledger().read_text().splitlines() if line]


def _ledger():
    return config.BOOKS_DIR / "usage.jsonl"
