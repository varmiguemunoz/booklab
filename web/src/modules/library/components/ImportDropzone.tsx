import type { ChangeEvent } from "react";
import { useImportBook } from "../hooks/useBooks";

export function ImportDropzone() {
  const importBook = useImportBook();

  function importChosenFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (file) importBook.mutate(file);
    event.target.value = "";
  }

  return (
    <div className={importBook.isPending ? "import is-busy" : "import"}>
      <label className="dropzone">
        <input
          type="file"
          accept="application/pdf"
          disabled={importBook.isPending}
          onChange={importChosenFile}
        />
        <span className="dropzone-title">Importar un PDF</span>
        <span className="dropzone-hint">
          {importBook.isPending
            ? "Leyendo el índice del libro…"
            : "Arrástralo aquí o haz clic para elegirlo"}
        </span>
      </label>
      {importBook.error && (
        <p className="error" role="alert">
          {importBook.error.message}
        </p>
      )}
    </div>
  );
}
