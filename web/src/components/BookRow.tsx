import { coverUrl } from "../api";
import { formatUsd } from "../format";
import { load } from "../reading";
import { Link } from "../router";
import type { LibraryBook } from "../types";
import { Figure } from "./Figure";

export function BookRow({ book }: { book: LibraryBook }) {
  const readPercent = load(book.id, "progress", 0);

  return (
    <li>
      <Link className="shelf-row" href={`/books/${book.id}`}>
        <img className="cover" src={coverUrl(book.id)} alt="" loading="lazy" />
        <span className="shelf-text">
          <span className="title">{book.title}</span>
          <span className="muted">{book.author || "Autor desconocido"}</span>
        </span>
        <dl className="figures">
          <Figure label="Capítulos" value={book.chapters.length} />
          <Figure label="Procesado" value={`${book.progress}%`} />
          <Figure label="Leído" value={`${readPercent}%`} />
          <Figure label="Gastado" value={formatUsd(book.cost)} />
        </dl>
      </Link>
    </li>
  );
}
