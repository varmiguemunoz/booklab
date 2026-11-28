import { useParams } from "react-router-dom";
import { PageSkeleton } from "../../core/components/PageSkeleton";
import { BookHeader } from "../components/BookHeader";
import { ChapterList } from "../components/ChapterList";
import { GoalForm } from "../components/GoalForm";
import { useBook } from "../hooks/useBook";
import { useReport } from "../hooks/useProcessing";
import { hasReadyChapters } from "../lib/report";
import type { Book } from "../types";
import "../book.css";

// Remounting the list when the selection changes on the server resets its local checkboxes.
const selectionKey = (book: Book) =>
  book.chapters
    .filter((chapter) => chapter.selected)
    .map((chapter) => chapter.n)
    .join(",");

export function BookPage() {
  const { bookId = "" } = useParams();
  const book = useBook(bookId);
  const report = useReport(bookId);
  const error = book.error ?? report.error;

  if (error) {
    return <p className="error">{error.message}</p>;
  }
  if (!book.data) return <PageSkeleton label="Cargando libro" rows={6} />;

  return (
    <>
      <BookHeader book={book.data} canRead={report.data && hasReadyChapters(report.data)} />
      {book.data.scanned && (
        <p className="error">Este PDF parece escaneado: no tiene texto que BookLab pueda leer.</p>
      )}
      <GoalForm book={book.data} />
      <ChapterList key={selectionKey(book.data)} book={book.data} report={report.data} />
    </>
  );
}
