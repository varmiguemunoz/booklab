import { AppShell } from "../components/AppShell";
import { BookRow } from "../components/BookRow";
import { ImportDropzone } from "../components/ImportDropzone";
import { SpendSummary } from "../components/SpendSummary";
import { useBooks } from "../queries";

export function LibraryPage() {
  const books = useBooks();

  return (
    <AppShell>
      <section className="intro">
        <h1 className="display">Tu biblioteca</h1>
        <p className="lead">Importar. Descubrir. Seleccionar. Aprender.</p>
        <ImportDropzone />
      </section>
      <SpendSummary />
      {books.error && <p className="error">{books.error.message}</p>}
      {books.data?.length === 0 && (
        <p className="empty">
          Tu biblioteca está vacía. Importa un libro técnico en PDF para empezar.
        </p>
      )}
      {Boolean(books.data?.length) && (
        <ul className="shelf">
          {books.data?.map((book) => (
            <BookRow key={book.id} book={book} />
          ))}
        </ul>
      )}
    </AppShell>
  );
}
