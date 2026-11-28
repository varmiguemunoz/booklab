import { type ComponentProps, type MouseEvent, useSyncExternalStore } from "react";

export type Route =
  | { page: "library" }
  | { page: "book"; bookId: string }
  | { page: "reader"; bookId: string };

export function matchRoute(path: string): Route {
  const [, books, bookId, read] = path.split("/");
  if (books !== "books" || !bookId) return { page: "library" };
  return read === "read" ? { page: "reader", bookId } : { page: "book", bookId };
}

function subscribe(onChange: () => void) {
  window.addEventListener("popstate", onChange);
  return () => window.removeEventListener("popstate", onChange);
}

export function usePath() {
  return useSyncExternalStore(subscribe, () => window.location.pathname);
}

export function navigate(path: string) {
  window.history.pushState(null, "", path);
  window.dispatchEvent(new PopStateEvent("popstate"));
}

export function Link({ href, ...props }: ComponentProps<"a"> & { href: string }) {
  function followInApp(event: MouseEvent) {
    if (event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    navigate(href);
  }

  return <a href={href} onClick={followInApp} {...props} />;
}
