import { load, save } from "../../core/lib/storage";
import type { Bookmark, ReaderChapter } from "../types";
import { readingPercent } from "./reading";

const VISIBLE_TOP_PX = 120;

// The section being read: the last one whose top has scrolled past the top bar.
export function visibleSection(chapterId: string): Bookmark | null {
  const sections = [...document.querySelectorAll<HTMLElement>(`#${chapterId} section`)];
  const section =
    sections.findLast((s) => s.getBoundingClientRect().top < VISIBLE_TOP_PX) ?? sections[0];
  if (!section) return null;
  const heading = section.querySelector("h2") ?? document.querySelector(`#${chapterId} h1`);
  return { anchor: section.id, title: heading?.textContent ?? "" };
}

export function trackProgress(bookId: string, chapterId: string, chapters: ReaderChapter[]) {
  const scrollable = document.documentElement.scrollHeight - window.innerHeight;
  const ratio = scrollable > 0 ? Math.min(1, window.scrollY / scrollable) : 1;
  const ratios = load<Record<string, number>>(bookId, "ratios", {});
  ratios[chapterId] = Math.max(ratios[chapterId] ?? 0, ratio);
  const percent = readingPercent(ratios, chapters);
  save(bookId, "ratios", ratios);
  save(bookId, "progress", percent);
  return percent;
}
