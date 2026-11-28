# Coding standards

BookLab must stay small enough that one person can read all of it in an afternoon and change any
part by hand. Every rule below serves that goal. `code-review` checks the diff against this file.

## Readability first

- **Read top to bottom.** Public functions first, private helpers (`_name`) below them, in the
  order they are called.
- **Names say what, not how.** `chapter_progress(book_id, chapter)` instead of `calc(b, c)`.
  If no honest name comes, the function does too much.
- **One job per function.** If you need "and" to describe it, split it.
- **Flat over nested.** Return early instead of stacking `if` blocks. Ruff enforces a maximum
  complexity of 8.
- **No clever one-liners.** A loop with a clear name beats a comprehension that needs a second
  read. Comprehensions are fine when they fit on one line and do one thing.
- **Plain data.** Books, chapters and sections are dictionaries that mirror `book.json`. Use a
  `NamedTuple` only for small internal records that never leave their module.

## Size limits

- **80 lines per file**, any language (`make lines`).
- **700 lines of code in total** across `.py`, `.js` and `.html`, counting every line that is not
  blank or a comment (`make budget`). CSS, prompts and tests have no total, but each file still
  respects 80 lines.
- When a file gets close to 80 lines, check its responsibility. Do not split it into helpers just
  to make it shorter.

## Comments

- At most one line, and only to explain **why**, never what.
- **If a piece of code needs more than two lines of comments, it is badly factored**: rename,
  split, or simplify it instead of explaining it.
- Each module starts with a one-line docstring saying what it owns.

## Modules

`booklab/` is the core and never imports Flask. `app.py` only turns HTTP requests into calls to
the core. Each module has a small interface and keeps its details private:

| Module | Owns |
|---|---|
| `config` | settings from the environment |
| `paths` | where each file of a book lives, and safe writes |
| `library` | books: import, load, save, selection, progress |
| `pdf` | reading a new PDF: metadata, chapter structure, cover |
| `text` | clean text of a page range, with code fenced |
| `ai` | the three model calls |
| `jobs` | the background queue that converts chapters |
| `render` | Markdown to HTML and the exportable book |

The text sent to the model lives in `prompts/*.md`, not in code.

No new module, class, wrapper or dependency without a concrete need that the existing ones cannot
cover.

## Language

Code, names and comments in English. User interface and generated books in Spanish, with "tú".

## Tests

- Unit tests only, with pytest. No end-to-end or browser tests.
- Test each module through its public functions, never its private helpers.
- Expected values are written by hand from a known example, never recomputed the way the code
  does it.
- Model calls are never made in tests: pass a fake function where the module accepts one.

## Tooling

- `make fmt` formats Python with ruff and JS with biome. CSS keeps one rule per line, written
  by hand; biome only lints it.
- `make check` must pass before a phase is done: format, lint, tests, line limits, budget.
