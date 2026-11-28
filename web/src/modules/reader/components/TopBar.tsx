import type { ReactNode } from "react";
import { LuBookmark, LuBookmarkCheck } from "react-icons/lu";
import logoUrl from "../../../assets/logo.webp";

type Props = {
  title: string;
  home?: ReactNode;
  tools?: ReactNode;
  percent: number;
  marked: boolean;
  onBookmark: () => void;
};

export function TopBar({ title, home, tools, percent, marked, onBookmark }: Props) {
  const label = marked ? "Quitar marcador de esta sección" : "Marcar esta sección";
  return (
    <header className="topbar">
      <span className="brand">
        <img src={logoUrl} alt="BookLab" width="18" height="21" />
      </span>
      {home}
      <span className="topbar-title">{title}</span>
      <span className="num topbar-progress" title="Leído">
        {percent}%
      </span>
      {tools}
      <button
        type="button"
        className="tool"
        aria-pressed={marked}
        aria-label={label}
        title={label}
        onClick={onBookmark}
      >
        {marked ? <LuBookmarkCheck aria-hidden="true" /> : <LuBookmark aria-hidden="true" />}
        {marked ? "Marcado" : "Marcar"}
      </button>
    </header>
  );
}
