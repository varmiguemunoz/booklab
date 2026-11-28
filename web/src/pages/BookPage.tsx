import { AppShell } from "../components/AppShell";
import { BookHeader } from "../components/BookHeader";
import { ChapterList } from "../components/ChapterList";
import { GoalForm } from "../components/GoalForm";
import { useBook, useReport } from "../queries";
import { hasReadyChapters } from "../report";
import type { Book } from "../types";

// Remounting the list when the selection changes on the server resets its local checkboxes.
const selectionKey = (book: Book) =>
  book.chapters
    .filter((chapter) => chapter.selected)
    .map((chapter) => chapter.n)
    .join(",");

export function BookPage({ bookId }: { bookId: string }) {
  const book = useBook(bookId);
  const report = useReport(bookId);
  const error = book.error ?? report.error;

  if (error) {
    return (
      <AppShell>
        <p className="error">{error.message}</p>
      </AppShell>
    );
  }
  if (!book.data || !report.data) return <AppShell />;

  return (
    <AppShell>
      <BookHeader book={book.data} canRead={hasReadyChapters(report.data)} />
      {book.data.scanned && (
        <p className="error">Este PDF parece escaneado: no tiene texto que BookLab pueda leer.</p>
      )}
      <GoalForm book={book.data} />
      <ChapterList key={selectionKey(book.data)} book={book.data} report={report.data} />
    </AppShell>
  );
}
