import { useBook, useChapters } from "../queries";
import { Reader } from "../reader/Reader";

export function ReaderPage({ bookId }: { bookId: string }) {
  const book = useBook(bookId);
  const chapters = useChapters(bookId);
  const error = book.error ?? chapters.error;

  if (error) return <p className="error">{error.message}</p>;
  if (!book.data || !chapters.data) return null;
  return <Reader book={book.data} chapters={chapters.data} homeHref={`/books/${bookId}`} />;
}
