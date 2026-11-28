import { matchRoutes } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { paths } from "../modules/core/lib/paths";
import { routes } from "./routes";

const lastMatch = (path: string) => matchRoutes(routes, path)?.at(-1);

describe("routes", () => {
  it("opens the library at the root", () => {
    expect(lastMatch(paths.library)?.route.index).toBe(true);
  });

  it("opens a book page and its reader with the book id", () => {
    const book = lastMatch(paths.book("c-1aa1"));
    expect(book?.route.path).toBe("books/:bookId");
    expect(book?.params.bookId).toBe("c-1aa1");

    const reader = lastMatch(paths.reader("c-1aa1"));
    expect(reader?.route.path).toBe("books/:bookId/read");
    expect(reader?.params.bookId).toBe("c-1aa1");
  });

  it("sends any other address to the not found page", () => {
    expect(lastMatch("/somewhere/else")?.route.path).toBe("*");
  });
});
