import { load } from "../../core/lib/storage";
import type { Bookmark, ReaderChapter } from "../types";

export const readPercent = (bookId: string) => load(bookId, "progress", 0);

export const chapterKey = (chapter: { n: number }) => `c${chapter.n}`;

export function chapterIdOf(anchor: string, chapters: ReaderChapter[]): string {
  const ids = chapters.map(chapterKey);
  const id = anchor.split("-")[0];
  return ids.includes(id) ? id : (ids[0] ?? "");
}

export function readingPercent(ratios: Record<string, number>, chapters: ReaderChapter[]): number {
  if (!chapters.length) return 0;
  const total = chapters.reduce((sum, chapter) => sum + (ratios[chapterKey(chapter)] ?? 0), 0);
  return Math.round((100 * total) / chapters.length);
}

export function withBookmark(bookmarks: Bookmark[], bookmark: Bookmark): Bookmark[] {
  const others = bookmarks.filter((saved) => saved.anchor !== bookmark.anchor);
  return [...others, bookmark];
}

export const withoutBookmark = (bookmarks: Bookmark[], anchor: string): Bookmark[] =>
  bookmarks.filter((saved) => saved.anchor !== anchor);
