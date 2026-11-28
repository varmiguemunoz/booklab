import type { Bookmark, ReaderChapter } from "./types";

// Same localStorage keys as the first version, so saved reading progress survives.
const storageKey = (bookId: string, name: string) => `booklab:${bookId}:${name}`;

export function load<T>(bookId: string, name: string, fallback: T): T {
  const stored = localStorage.getItem(storageKey(bookId, name));
  return stored === null ? fallback : (JSON.parse(stored) as T);
}

export function save(bookId: string, name: string, value: unknown) {
  localStorage.setItem(storageKey(bookId, name), JSON.stringify(value));
}

export const chapterKey = (chapter: { n: number }) => `c${chapter.n}`;

export function chapterTitle(chapter: { title: string; title_es?: string }): string {
  return chapter.title_es || chapter.title;
}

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
