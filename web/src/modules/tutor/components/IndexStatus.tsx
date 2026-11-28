import type { IndexState } from "../types";

type Props = { state?: IndexState; error: Error | null; onRetry: () => void };

export function IndexStatus({ state, error, onRetry }: Props) {
  const failure = error?.message ?? (state?.status === "error" ? state.error : null);
  if (failure) {
    return (
      <p className="tutor-index is-error" role="alert">
        {failure}{" "}
        <button type="button" className="link-button" onClick={onRetry}>
          Reintentar
        </button>
      </p>
    );
  }
  if (state?.status !== "indexing") return null;

  const known = state.total > 0;
  return (
    <div className="tutor-index" role="status">
      <p>
        {known ? (
          <>
            Indexando el libro · <span className="num">{state.done}</span> de{" "}
            <span className="num">{state.total}</span> fragmentos
          </>
        ) : (
          "Preparando el libro para el tutor…"
        )}
      </p>
      <progress max={known ? state.total : undefined} value={known ? state.done : undefined} />
    </div>
  );
}
