# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Python + Flask as a JSON API; React + TypeScript built with Vite for the interface, with
TanStack Query for server data; plain CSS. PyMuPDF for PDFs, the OpenAI API for the model,
markdown-it-py + Pygments for rendering. Runs locally on a MacBook Air M1. The user moved the
interface to React + Vite in the second iteration.

## Users

One person: a developer who studies from long technical PDFs (around 600 pages, mostly in
English) and wants to learn specific topics in depth, in Spanish, without reading the whole book.
Example goal: "dominar C a nivel intermedio: punteros, memoria, estructuras de datos, compilación
y programación de sistemas, omitiendo los fundamentos que ya conozco".

## Product Purpose

Turn a technical PDF into a personal study book: import it, state a goal, let the model pick the
relevant chapters, confirm the selection, and read each chapter converted into a faithful,
well-structured Spanish study text. Success means the reader actually learns from the book,
reading in BookLab or in the exported HTML, without losing technical depth.

## Positioning

Not a summarizer and not a literal translator. Only the selected chapters are processed, section
by section, keeping every concept, example, formula and line of code from the author, and adding
study apparatus (introduction, key concepts, common mistakes, uses, summary) that is always
marked as added by BookLab.

## Operating Context

Used on a laptop, often at night, in long reading sessions. Processing takes minutes per chapter,
so the reader starts reading the first chapter while the rest are still converting. Exported books
are opened from Finder in any browser, offline.

## Capabilities and Constraints

- Import PDF, read its outline, show a library with cover, title, author, chapter count,
  processing progress and reading progress.
- Goal → chapter picks with relevance and reason → editable selection.
- Per-section conversion in a background queue that resumes after a restart.
- Reader: table of contents, chapter navigation, bookmarks, reading progress, tables,
  syntax-highlighted code. One light theme only, by the user's choice.
- Export: one self-contained `<id>.html`.
- Conversion explains each topic for someone seeing it for the first time, with no English
  terms in parentheses; any chapter can be regenerated.
- Library shows tokens used and estimated money spent on OpenAI, total and per book.
- Data lives in `books/` inside the repo, never committed.
- Out of scope for v1: OCR of scanned PDFs, extracting figures (referenced by page instead),
  rendered math (kept as text), search, user notes.
- Code: at most 80 lines per file and about 700 lines in total; readability over cleverness.

## Brand Commitments

- Name: BookLab. Motto: "Importar. Descubrir. Seleccionar. Aprender."
- Logo: `static/img/logo.webp`, cream panels and one orange rhombus. Never recolored.
- UI copy in Spanish, addressing the reader as "tú".

## Evidence on Hand

No real users, metrics or testimonials. Content is the reader's own PDFs; never invent sample
books in the UI.

## Product Principles

1. Fidelity to the author first; anything added is visibly marked.
2. Reading comes before managing: every screen leads toward reading.
3. Never make the reader wait for the whole book.
4. Everything stays on the reader's machine and is readable as plain files.

## Accessibility & Inclusion

WCAG AA contrast, full keyboard navigation in the reader, visible focus, and
respect for `prefers-reduced-motion`.

<!-- Inferred from the user's written brief, without an interview round: the user asked to proceed. -->
