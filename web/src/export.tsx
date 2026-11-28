import "./modules/core/styles/fonts.css";
import "./modules/core/styles/tokens.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { Reader } from "./modules/reader/components/Reader";
import type { ReaderBook, ReaderChapter } from "./modules/reader/types";

// The exported file carries its book as JSON, written by render.export_html.
const embedded = document.getElementById("book") as HTMLElement;
const { book, chapters } = JSON.parse(embedded.textContent ?? "") as {
  book: ReaderBook;
  chapters: ReaderChapter[];
};
document.title = book.title;

createRoot(document.getElementById("root") as HTMLElement).render(
  <StrictMode>
    <Reader book={book} chapters={chapters} />
  </StrictMode>,
);
