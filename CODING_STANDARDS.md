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
- **1.500 lines of code in total** across `.py`, `.ts` and `.tsx`, counting every line that is
  not blank or a comment (`make budget`). CSS, prompts and tests have no total, but each file
  still respects 80 lines.
- When a file gets close to 80 lines, check its responsibility. Do not split it into helpers just
  to make it shorter.

## Comments

- At most one line, and only to explain **why**, never what.
- **If a piece of code needs more than two lines of comments, it is badly factored**: rename,
  split, or simplify it instead of explaining it.
- Each module starts with a one-line docstring saying what it owns.

## Modules

`booklab/` is the core and never imports Flask. `api.py` only turns HTTP requests into calls to
the core; `app.py` starts everything and serves the compiled interface. Each module has a small
interface and keeps its details private:

| Module | Owns |
|---|---|
| `config` | settings from the environment |
| `paths` | where each file of a book lives, book ids, and safe writes |
| `library` | books: import, load, save, selection, progress |
| `pdf` | reading a new PDF: metadata, chapter structure, cover |
| `text` | clean text of a page range, with code fenced |
| `ai` | the three model calls, in parts of three pages for conversion |
| `usage` | tokens of every model call and their estimated cost (`pricing.json`) |
| `jobs` | the background queue that converts chapters |
| `render` | Markdown to HTML and the exportable book |

The text sent to the model lives in `prompts/*.md`, not in code.

No new module, class, wrapper or dependency without a concrete need that the existing ones cannot
cover.

## Frontend (`web/src`)

| Place | Owns |
|---|---|
| `api.ts` | every URL of the API; the only place that calls `fetch` |
| `queries.ts` | TanStack Query hooks: what is cached, polled and invalidated |
| `router.tsx` | the three routes and `<Link>` |
| `report.ts`, `reading.ts`, `format.ts` | pure functions, tested with Vitest |
| `pages/` | one component per screen; they load data and pass it down |
| `components/` | library and book page pieces; data only through props |
| `reader/` | the reader, shared by the app and the exported file; it never fetches |
| `styles/` | the CSS of DESIGN.md, one file per surface |

- Server data lives in TanStack Query. No global state, no Context.
- Derive values during render. `useEffect` only to sync with the browser (hash, scroll,
  `localStorage`), never to compute something.
- No `useMemo`, `useCallback` or `memo` unless a measured problem asks for it.
- Components keep the class names of the CSS; no inline styles.

## Language

Code, names and comments in English. User interface and generated books in Spanish, with "tú".

## Tests

- Unit tests only: pytest for Python, Vitest for the pure frontend functions. No end-to-end or
  browser tests.
- Test each module through its public functions, never its private helpers.
- Expected values are written by hand from a known example, never recomputed the way the code
  does it.
- Model calls are never made in tests: replace the OpenAI client or pass a fake function.

## Tooling

- `make fmt` formats Python with ruff and TypeScript with biome. CSS keeps one rule per line,
  written by hand; biome only lints it.
- `make check` must pass before a phase is done: format, lint, types, tests, line limits, budget.
