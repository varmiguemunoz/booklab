import { statusText } from "../lib/report";
import type { Report } from "../types";

type Props = { report?: Report; selectedCount: number; sending: boolean; sendError?: Error | null };

export function ActionBar({ report, selectedCount, sending, sendError }: Props) {
  const error = sendError?.message ?? report?.error;
  const status = error ?? (report ? statusText(report) : "");
  const statusClass = error
    ? "status-line is-error"
    : report?.current
      ? "status-line is-live"
      : "status-line";

  return (
    <footer className="action-bar">
      <p className={statusClass} aria-live="polite">
        {status}
      </p>
      <span className="muted">
        <span className="num">{selectedCount}</span> seleccionados
      </span>
      <button className="button" type="submit" disabled={sending}>
        Procesar selección
      </button>
    </footer>
  );
}
