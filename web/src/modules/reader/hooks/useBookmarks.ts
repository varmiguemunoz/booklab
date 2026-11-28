import { useState } from "react";
import { load, save } from "../../core/lib/storage";
import { visibleSection } from "../lib/position";
import { withBookmark, withoutBookmark } from "../lib/reading";
import type { Bookmark } from "../types";

export function useBookmarks(bookId: string, chapterId: string) {
  const [bookmarks, setBookmarks] = useState(() => load<Bookmark[]>(bookId, "bookmarks", []));

  function update(next: Bookmark[]) {
    save(bookId, "bookmarks", next);
    setBookmarks(next);
  }

  // Marks the section being read, or unmarks it when it is already marked.
  function toggle() {
    const section = visibleSection(chapterId);
    if (!section) return;
    const marked = bookmarks.some((saved) => saved.anchor === section.anchor);
    update(marked ? withoutBookmark(bookmarks, section.anchor) : withBookmark(bookmarks, section));
  }

  return {
    bookmarks,
    toggle,
    remove: (anchor: string) => update(withoutBookmark(bookmarks, anchor)),
  };
}
