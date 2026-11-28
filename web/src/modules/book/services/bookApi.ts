import { postJson, request } from "../../core/lib/http";
import type { Book, Report } from "../types";

export const bookApi = {
  book: (id: string) => request<Book>(`/books/${id}`),
  report: (id: string) => request<Report>(`/books/${id}/status`),

  suggest: (id: string, goal: string) => request<Book>(`/books/${id}/suggest`, postJson({ goal })),

  process: (id: string, chapters: number[]) =>
    request<Report>(`/books/${id}/process`, postJson({ chapters })),

  regenerate: (id: string, chapter: number) =>
    request<Report>(`/books/${id}/chapters/${chapter}/regenerate`, { method: "POST" }),

  pause: (id: string, chapter: number) =>
    request<Report>(`/books/${id}/chapters/${chapter}/pause`, { method: "POST" }),

  resume: (id: string, chapter: number) =>
    request<Report>(`/books/${id}/chapters/${chapter}/resume`, { method: "POST" }),

  removeFromQueue: (id: string, chapter: number) =>
    request<Report>(`/books/${id}/chapters/${chapter}/queue`, { method: "DELETE" }),
};

export const coverUrl = (id: string) => `/api/books/${id}/cover`;
export const exportUrl = (id: string) => `/api/books/${id}/export`;
