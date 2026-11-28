import { coverUrl, exportUrl } from "../api";
import { Link } from "../router";
import type { Book } from "../types";

export function BookHeader({ book, canRead }: { book: Book; canRead: boolean }) {
  return (
    <header className="book-head">
      <img className="cover" src={coverUrl(book.id)} alt="" />
      <div>
        <h1 className="display">{book.title}</h1>
        <p className="muted">
          {book.author || "Autor desconocido"} · <span className="num">{book.pages}</span> páginas
        </p>
        {canRead && (
          <p className="actions">
            <Link className="button" href={`/books/${book.id}/read`}>
              Leer
            </Link>
            <a className="link" href={exportUrl(book.id)}>
              Exportar HTML
            </a>
          </p>
        )}
      </div>
    </header>
  );
}
