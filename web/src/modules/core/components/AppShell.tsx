import { Suspense } from "react";
import { Link, Outlet } from "react-router-dom";
import logoUrl from "../../../assets/logo.webp";
import { paths } from "../lib/paths";
import { PageSkeleton } from "./PageSkeleton";

export function AppShell() {
  return (
    <div className="app">
      <header className="masthead">
        <Link className="brand" to={paths.library}>
          <img src={logoUrl} alt="" width="32" height="36" />
          BookLab
        </Link>
      </header>
      <main className="wrap">
        <Suspense fallback={<PageSkeleton />}>
          <Outlet />
        </Suspense>
      </main>
    </div>
  );
}
