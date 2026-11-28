import logoUrl from "../assets/logo.webp";

type Props = { title: string; homeHref?: string; percent: number; onBookmark: () => void };

export function TopBar({ title, homeHref, percent, onBookmark }: Props) {
  const logo = <img src={logoUrl} alt="BookLab" width="18" height="21" />;

  return (
    <header className="topbar">
      {homeHref ? (
        <a className="brand" href={homeHref}>
          {logo}
        </a>
      ) : (
        <span className="brand">{logo}</span>
      )}
      <span className="topbar-title">{title}</span>
      <span className="num topbar-progress" title="Leído">
        {percent}%
      </span>
      <button type="button" className="tool" onClick={onBookmark}>
        Marcar
      </button>
    </header>
  );
}
