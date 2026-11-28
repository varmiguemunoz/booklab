import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { Reader } from "./reader/Reader";
import "./styles/fonts.css";
import "./styles/tokens.css";
import "./styles/reader.css";
import "./styles/content.css";
import "./styles/code.css";
import type { Book, ReaderChapter } from "./types";

// The exported file carries its book as JSON, written by render.export_html.
const embedded = document.getElementById("book") as HTMLElement;
const { book, chapters } = JSON.parse(embedded.textContent ?? "") as {
  book: Book;
  chapters: ReaderChapter[];
};
document.title = book.title;

createRoot(document.getElementById("root") as HTMLElement).render(
  <StrictMode>
    <Reader book={book} chapters={chapters} />
  </StrictMode>,
);
