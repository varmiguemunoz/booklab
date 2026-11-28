# Glossary

The words BookLab uses in code, UI and docs. Use them exactly.

| Term (code) | UI (español) | Meaning |
|---|---|---|
| **Library** (`library`) | Biblioteca | Every imported book, stored under `books/`. |
| **Book** (`book`) | Libro | One imported PDF plus everything generated from it. Mirrors `book.json`. |
| **Source** (`source.pdf`) | Original | The copy of the imported PDF. Never modified. |
| **Goal** (`goal`) | Objetivo | What the reader wants to learn, in their own words. |
| **Chapter** (`chapter`) | Capítulo | A top-level part of the book with a page range (`start`, `end`). |
| **Section** (`section`) | Sección | A part of a chapter. The unit the model converts, one file each. |
| **Pick** (`pick`) | Sugerencia | The model's verdict on one chapter: `relevance` 1–5, `why`, `selected`. |
| **Selection** (`selected`) | Selección | The chapters the reader confirmed to study. |
| **Conversion** (`convert_section`) | Conversión | Turning one section of the source into a Spanish study text in Markdown. |
| **Wrap** (`wrap.md`) | Cierre | Chapter closing written by BookLab: key concepts, common mistakes, uses, summary. |
| **Added content** | Añadido por BookLab | Anything not from the author. Always marked: blockquotes and the wrap. |
| **Progress** | Progreso | Processing progress: converted sections over selected sections. |
| **Reading progress** | Lectura | How far the reader got. Lives in the browser's `localStorage`. |
| **Reader** (`reader.html`) | Lector | The page where a book is read. The same page is exported. |
| **Export** (`export/index.html`) | Exportar | A single self-contained HTML file of the book. |
