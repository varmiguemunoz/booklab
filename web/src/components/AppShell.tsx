import type { ReactNode } from "react";
import logoUrl from "../assets/logo.webp";
import { Link } from "../router";

export function AppShell({ children }: { children?: ReactNode }) {
  return (
    <div className="app">
      <header className="masthead">
        <Link className="brand" href="/">
          <img src={logoUrl} alt="" width="32" height="36" />
          BookLab
        </Link>
      </header>
      <main className="wrap">{children}</main>
    </div>
  );
}
