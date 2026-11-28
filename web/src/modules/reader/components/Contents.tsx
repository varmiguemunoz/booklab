import { useState } from "react";
import { LuX } from "react-icons/lu";
import { chapterTitle } from "../../book/lib/chapterTitle";
import { chapterKey } from "../lib/reading";
import type { Bookmark, ReaderChapter } from "../types";

const NARROW_SCREEN = "(max-width: 60rem)";

type Props = {
  chapters: ReaderChapter[];
  currentId: string;
  bookmarks: Bookmark[];
  onRemoveBookmark: (anchor: string) => void;
};

export function Contents({ chapters, currentId, bookmarks, onRemoveBookmark }: Props) {
  const [open, setOpen] = useState(() => !window.matchMedia(NARROW_SCREEN).matches);

  return (
    <details
      className="contents"
      open={open}
      onToggle={(event) => setOpen(event.currentTarget.open)}
    >
      <summary>Contenido</summary>
      <ol className="toc">
        {chapters.map((chapter) => (
          <li key={chapter.n} data-current={chapterKey(chapter) === currentId || undefined}>
            <a href={`#${chapterKey(chapter)}`}>{chapterTitle(chapter)}</a>
            <ol>
              {chapter.sections.map((section) => (
                <li key={section.anchor}>
                  <a href={`#${section.anchor}`}>{section.title}</a>
                </li>
              ))}
            </ol>
          </li>
        ))}
      </ol>
      <p className="label">Marcadores</p>
      {bookmarks.length === 0 && <p className="muted">Aún no marcaste ninguna sección.</p>}
      <ol className="bookmarks">
        {bookmarks.map((bookmark) => (
          <li key={bookmark.anchor}>
            <a href={`#${bookmark.anchor}`}>{bookmark.title}</a>
            <button
              type="button"
              className="bookmark-remove"
              aria-label={`Quitar marcador: ${bookmark.title}`}
              title="Quitar marcador"
              onClick={() => onRemoveBookmark(bookmark.anchor)}
            >
              <LuX aria-hidden="true" />
            </button>
          </li>
        ))}
      </ol>
    </details>
  );
}
