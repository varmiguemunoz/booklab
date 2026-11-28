import type { Book, LibraryBook, ReaderChapter, Report, Usage } from "./types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, init);
  const body = await response.json();
  if (!response.ok) throw new Error(body.error ?? "Algo salió mal. Vuelve a intentarlo.");
  return body as T;
}

function postJson(data: unknown): RequestInit {
  return {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  };
}

export const api = {
  books: () => request<LibraryBook[]>("/books"),
  book: (id: string) => request<Book>(`/books/${id}`),
  report: (id: string) => request<Report>(`/books/${id}/status`),
  chapters: (id: string) => request<ReaderChapter[]>(`/books/${id}/chapters`),
  usage: () => request<Usage>("/usage"),

  importBook(file: File) {
    const form = new FormData();
    form.append("pdf", file);
    return request<Book>("/books", { method: "POST", body: form });
  },

  suggest: (id: string, goal: string) => request<Book>(`/books/${id}/suggest`, postJson({ goal })),

  process: (id: string, chapters: number[]) =>
    request<Report>(`/books/${id}/process`, postJson({ chapters })),

  regenerate: (id: string, chapter: number) =>
    request<Report>(`/books/${id}/chapters/${chapter}/regenerate`, { method: "POST" }),
};

export const coverUrl = (id: string) => `/api/books/${id}/cover`;
export const exportUrl = (id: string) => `/api/books/${id}/export`;
