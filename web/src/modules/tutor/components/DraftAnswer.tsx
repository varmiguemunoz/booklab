import type { Draft } from "../lib/draft";
import { Markdown } from "./Markdown";
import { Question, Sources } from "./Message";

type Props = { draft: Draft; onRetry: () => void };

export function DraftAnswer({ draft, onRetry }: Props) {
  const status = draft.searching
    ? `Buscando en el libro: ${draft.searching.join(" · ")}`
    : "Pensando…";

  return (
    <>
      <Question text={draft.question} />
      <div className="turn-answer" aria-live="polite">
        {draft.text && <Markdown text={draft.text} live />}
        <Sources sources={draft.sources} />
        {draft.error ? (
          <p className="turn-error" role="alert">
            {draft.error}{" "}
            <button type="button" className="link-button" onClick={onRetry}>
              Reintentar
            </button>
          </p>
        ) : (
          !draft.text && <p className="turn-status">{status}</p>
        )}
      </div>
    </>
  );
}
