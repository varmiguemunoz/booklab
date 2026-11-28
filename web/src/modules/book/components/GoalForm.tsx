import type { FormEvent } from "react";
import { useSuggest } from "../hooks/useBook";
import type { Book } from "../types";

export function GoalForm({ book }: { book: Book }) {
  const suggest = useSuggest(book.id);

  function askForSuggestions(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    suggest.mutate(String(new FormData(event.currentTarget).get("goal")));
  }

  const idleLabel = book.goal ? "Volver a sugerir" : "Sugerir capítulos";

  return (
    <form className="goal" onSubmit={askForSuggestions}>
      <label htmlFor="goal" className="title">
        ¿Qué quieres aprender de este libro?
      </label>
      <textarea
        id="goal"
        name="goal"
        rows={3}
        required
        defaultValue={book.goal}
        placeholder="Ej.: dominar punteros y memoria en C. Ya conozco la sintaxis básica."
      />
      <button
        type="submit"
        className={book.goal ? "button ghost" : "button"}
        disabled={suggest.isPending}
      >
        {suggest.isPending ? "Leyendo el índice…" : idleLabel}
      </button>
      {suggest.error && (
        <p className="error" role="alert">
          {suggest.error.message}
        </p>
      )}
    </form>
  );
}
