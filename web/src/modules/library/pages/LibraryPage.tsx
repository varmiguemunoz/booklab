import { SpendSummary } from "../../usage/components/SpendSummary";
import { BookShelf } from "../components/BookShelf";
import { ImportDropzone } from "../components/ImportDropzone";
import "../library.css";

export function LibraryPage() {
  return (
    <>
      <section className="intro">
        <h1 className="display">Tu biblioteca</h1>
        <p className="lead">Importar. Descubrir. Seleccionar. Aprender.</p>
        <ImportDropzone />
      </section>
      <SpendSummary />
      <BookShelf />
    </>
  );
}
