import { useEffect, useState } from "react";
import { chapterIdOf, load, readingPercent, save, withBookmark } from "../reading";
import type { Bookmark, ReaderChapter } from "../types";

const VISIBLE_TOP_PX = 120;

export function useReadingState(bookId: string, chapters: ReaderChapter[]) {
  const [anchor, setAnchor] = useState(() => currentHash() || load(bookId, "last", ""));
  const [percent, setPercent] = useState(() => load(bookId, "progress", 0));
  const [bookmarks, setBookmarks] = useState(() => load<Bookmark[]>(bookId, "bookmarks", []));
  const chapterId = chapterIdOf(anchor, chapters);

  useEffect(() => {
    const followHash = () => setAnchor(currentHash());
    window.addEventListener("hashchange", followHash);
    return () => window.removeEventListener("hashchange", followHash);
  }, []);

  useEffect(() => {
    const target = anchor === chapterId ? null : document.getElementById(anchor);
    if (target) target.scrollIntoView();
    else window.scrollTo(0, 0);
    save(bookId, "last", anchor || chapterId);
  }, [bookId, anchor, chapterId]);

  useEffect(() => {
    const track = () =>
      requestAnimationFrame(() => setPercent(trackProgress(bookId, chapterId, chapters)));
    window.addEventListener("scroll", track, { passive: true });
    return () => window.removeEventListener("scroll", track);
  }, [bookId, chapterId, chapters]);

  function addBookmark() {
    const sections = [...document.querySelectorAll<HTMLElement>(`#${chapterId} section`)];
    const section =
      sections.findLast((s) => s.getBoundingClientRect().top < VISIBLE_TOP_PX) ?? sections[0];
    if (!section) return;
    const heading = section.querySelector("h2") ?? document.querySelector(`#${chapterId} h1`);
    const next = withBookmark(bookmarks, { anchor: section.id, title: heading?.textContent ?? "" });
    save(bookId, "bookmarks", next);
    setBookmarks(next);
  }

  return { chapterId, percent, bookmarks, addBookmark };
}

function currentHash() {
  return window.location.hash.slice(1);
}

function trackProgress(bookId: string, chapterId: string, chapters: ReaderChapter[]) {
  const scrollable = document.documentElement.scrollHeight - window.innerHeight;
  const ratio = scrollable > 0 ? Math.min(1, window.scrollY / scrollable) : 1;
  const ratios = load<Record<string, number>>(bookId, "ratios", {});
  ratios[chapterId] = Math.max(ratios[chapterId] ?? 0, ratio);
  const percent = readingPercent(ratios, chapters);
  save(bookId, "ratios", ratios);
  save(bookId, "progress", percent);
  return percent;
}
