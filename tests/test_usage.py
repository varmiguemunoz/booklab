import json

from booklab import usage


def write_ledger(books_dir, entries):
    books_dir.mkdir(parents=True)
    lines = [json.dumps(entry) for entry in entries]
    (books_dir / "usage.jsonl").write_text("\n".join(lines) + "\n")


def entry(book, task, model="gpt-6.2-sol", tokens=(1_000_000, 0, 100_000)):
    input_tokens, cached, output = tokens
    return {"at": "2026-11-28T10:00:00+00:00", "book": book, "task": task, "model": model,
            "input": input_tokens, "cached": cached, "output": output}  # fmt: skip


def test_nothing_recorded_means_nothing_spent(books_dir):
    spent = usage.summary()
    assert (spent["since"], spent["total"]["usd"]) == (None, 0)


def test_costs_follow_the_price_table(books_dir):
    write_ledger(books_dir, [entry("c", "convert"), entry("c", "suggest", tokens=(0, 0, 0))])
    spent = usage.summary()
    assert spent["total"]["usd"] == 3.0
    assert spent["by_task"]["convert"]["usd"] == 3.0
    assert spent["by_book"]["c"]["output"] == 100_000


def test_cached_input_is_cheaper_than_fresh_input(books_dir):
    write_ledger(books_dir, [entry("c", "convert", tokens=(1_000_000, 1_000_000, 0))])
    assert usage.summary()["total"]["usd"] == 0.1


def test_models_without_price_are_listed_and_cost_nothing(books_dir):
    write_ledger(books_dir, [entry("c", "convert", model="gpt-unknown")])
    spent = usage.summary()
    assert (spent["unpriced_models"], spent["total"]["usd"]) == (["gpt-unknown"], 0)
