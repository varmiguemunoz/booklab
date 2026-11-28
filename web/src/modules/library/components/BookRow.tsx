import { Link } from "react-router-dom";
import { coverUrl } from "../../book/services/bookApi";
import { Figure } from "../../core/components/Figure";
import { formatUsd } from "../../core/lib/format";
import { paths } from "../../core/lib/paths";
import { readPercent } from "../../reader/lib/reading";
import type { LibraryBook } from "../types";

export function BookRow({ book }: { book: LibraryBook }) {
  const read = readPercent(book.id);

  return (
    <li>
      <Link className="shelf-row" to={paths.book(book.id)}>
        <img className="cover" src={coverUrl(book.id)} alt="" loading="lazy" />
        <span className="shelf-text">
          <span className="title">{book.title}</span>
          <span className="muted">{book.author || "Autor desconocido"}</span>
        </span>
        <dl className="figures">
          <Figure label="Capítulos" value={book.chapters.length} />
          <Figure label="Procesado" value={`${book.progress}%`} />
          <Figure label="Leído" value={`${read}%`} />
          <Figure label="Gastado" value={formatUsd(book.cost)} />
        </dl>
      </Link>
    </li>
  );
}
