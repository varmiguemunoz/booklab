import { BookPage } from "./pages/BookPage";
import { LibraryPage } from "./pages/LibraryPage";
import { ReaderPage } from "./pages/ReaderPage";
import { matchRoute, usePath } from "./router";

export function App() {
  const route = matchRoute(usePath());
  if (route.page === "book") return <BookPage bookId={route.bookId} />;
  if (route.page === "reader") return <ReaderPage bookId={route.bookId} />;
  return <LibraryPage />;
}
