import { LuArrowLeft } from "react-icons/lu";
import { Link, useParams } from "react-router-dom";
import { useBook } from "../../book/hooks/useBook";
import { PageSkeleton } from "../../core/components/PageSkeleton";
import { paths } from "../../core/lib/paths";
import { TutorButton } from "../../tutor/components/TutorButton";
import { Reader } from "../components/Reader";
import { useChapters } from "../hooks/useChapters";

export function ReaderPage() {
  const { bookId = "" } = useParams();
  const book = useBook(bookId);
  const chapters = useChapters(bookId);
  const error = book.error ?? chapters.error;

  if (error) return <p className="error">{error.message}</p>;
  if (!book.data || !chapters.data)
    return <PageSkeleton className="reader-skeleton" rows={6} label="Cargando lectura" />;

  const back = (
    <Link className="tool" to={paths.book(bookId)}>
      <LuArrowLeft aria-hidden="true" /> Libro
    </Link>
  );
  return (
    <Reader
      book={book.data}
      chapters={chapters.data}
      home={back}
      tools={<TutorButton bookId={bookId} />}
    />
  );
}
