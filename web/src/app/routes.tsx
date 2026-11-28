import { lazy, Suspense } from "react";
import type { RouteObject } from "react-router-dom";
import { AppShell } from "../modules/core/components/AppShell";
import { PageSkeleton } from "../modules/core/components/PageSkeleton";
import { RouteError } from "../modules/core/components/RouteError";

// Each page is its own chunk, fetched the first time its route opens.
const LibraryPage = lazy(() =>
  import("../modules/library/pages/LibraryPage").then((m) => ({ default: m.LibraryPage })),
);
const BookPage = lazy(() =>
  import("../modules/book/pages/BookPage").then((m) => ({ default: m.BookPage })),
);
const ReaderPage = lazy(() =>
  import("../modules/reader/pages/ReaderPage").then((m) => ({ default: m.ReaderPage })),
);

// Every page of the app. The reader sits outside the shell because it uses the whole screen.
export const routes: RouteObject[] = [
  {
    path: "/",
    element: <AppShell />,
    children: [
      {
        errorElement: <RouteError />,
        children: [
          { index: true, element: <LibraryPage /> },
          { path: "books/:bookId", element: <BookPage /> },
          { path: "*", element: <RouteError /> },
        ],
      },
    ],
  },
  {
    path: "books/:bookId/read",
    element: (
      <Suspense fallback={<PageSkeleton />}>
        <ReaderPage />
      </Suspense>
    ),
    errorElement: <RouteError />,
  },
];
