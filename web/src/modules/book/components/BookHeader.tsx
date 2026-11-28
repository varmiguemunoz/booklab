import { LuBookOpen, LuDownload } from "react-icons/lu";
import { Link } from "react-router-dom";
import { Skeleton } from "../../core/components/Skeleton";
import { paths } from "../../core/lib/paths";
import { coverUrl, exportUrl } from "../services/bookApi";
import type { Book } from "../types";

// `canRead` is unknown (undefined) until the processing report arrives.
export function BookHeader({ book, canRead }: { book: Book; canRead?: boolean }) {
  return (
    <header className="book-head">
      <img className="cover" src={coverUrl(book.id)} alt="" />
      <div>
        <h1 className="display">{book.title}</h1>
        <p className="muted">
          {book.author || "Autor desconocido"} · <span className="num">{book.pages}</span> páginas
        </p>
        {canRead === undefined && <Skeleton className="actions-skeleton" />}
        {canRead && (
          <p className="actions">
            <Link className="button" to={paths.reader(book.id)}>
              <LuBookOpen aria-hidden="true" /> Leer
            </Link>
            <a className="link" href={exportUrl(book.id)}>
              <LuDownload aria-hidden="true" /> Exportar HTML
            </a>
          </p>
        )}
      </div>
    </header>
  );
}
