import type { Book } from "../../book/types";
import { request } from "../../core/lib/http";
import type { LibraryBook } from "../types";

export const libraryApi = {
  books: () => request<LibraryBook[]>("/books"),

  importBook(file: File) {
    const form = new FormData();
    form.append("pdf", file);
    return request<Book>("/books", { method: "POST", body: form });
  },
};
