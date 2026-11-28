import { Skeleton } from "../../core/components/Skeleton";
import { useBooks } from "../hooks/useBooks";
import { BookRow } from "./BookRow";

export function BookShelf() {
  const books = useBooks();

  if (books.isPending) {
    return (
      <ul className="shelf" role="status" aria-label="Cargando biblioteca">
        {[0, 1, 2].map((row) => (
          <li key={row} className="shelf-row">
            <Skeleton width="4rem" height="5.5rem" />
            <Skeleton width="55%" height="1.25rem" />
          </li>
        ))}
      </ul>
    );
  }
  if (books.error) return <p className="error">{books.error.message}</p>;
  if (books.data.length === 0) {
    return (
      <p className="empty">
        Tu biblioteca está vacía. Importa un libro técnico en PDF para empezar.
      </p>
    );
  }
  return (
    <ul className="shelf">
      {books.data.map((book) => (
        <BookRow key={book.id} book={book} />
      ))}
    </ul>
  );
}
