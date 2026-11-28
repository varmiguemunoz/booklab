import { useEffect, useState } from "react";
import { load, save } from "../../core/lib/storage";
import { trackProgress, visibleSection } from "../lib/position";
import { chapterIdOf } from "../lib/reading";
import type { ReaderChapter } from "../types";
import { useBookmarks } from "./useBookmarks";

export function useReadingState(bookId: string, chapters: ReaderChapter[]) {
  const [anchor, setAnchor] = useState(() => currentHash() || load(bookId, "last", ""));
  const [percent, setPercent] = useState(() => load(bookId, "progress", 0));
  const [sectionAnchor, setSectionAnchor] = useState("");
  const chapterId = chapterIdOf(anchor, chapters);
  const marks = useBookmarks(bookId, chapterId);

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
    setSectionAnchor(visibleSection(chapterId)?.anchor ?? "");
  }, [bookId, anchor, chapterId]);

  useEffect(() => {
    const track = () =>
      requestAnimationFrame(() => {
        setPercent(trackProgress(bookId, chapterId, chapters));
        setSectionAnchor(visibleSection(chapterId)?.anchor ?? "");
      });
    window.addEventListener("scroll", track, { passive: true });
    return () => window.removeEventListener("scroll", track);
  }, [bookId, chapterId, chapters]);

  const isMarked = marks.bookmarks.some((saved) => saved.anchor === sectionAnchor);
  return { chapterId, percent, isMarked, ...marks };
}

function currentHash() {
  return window.location.hash.slice(1);
}
