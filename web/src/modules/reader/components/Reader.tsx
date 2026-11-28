import type { ReactNode } from "react";
import { useReadingState } from "../hooks/useReadingState";
import { chapterKey } from "../lib/reading";
import type { ReaderBook, ReaderChapter } from "../types";
import { ChapterView } from "./ChapterView";
import { Contents } from "./Contents";
import { TopBar } from "./TopBar";
import "../styles/reader.css";
import "../styles/content.css";
import "../styles/code.css";

type Props = { book: ReaderBook; chapters: ReaderChapter[]; home?: ReactNode; tools?: ReactNode };

// Shared by the app and the exported file: it never fetches, it only shows what it is given.
export function Reader({ book, chapters, home, tools }: Props) {
  const reading = useReadingState(book.id, chapters);
  const index = chapters.findIndex((chapter) => chapterKey(chapter) === reading.chapterId);

  return (
    <div className="reader">
      <TopBar
        title={book.title}
        home={home}
        tools={tools}
        percent={reading.percent}
        marked={reading.isMarked}
        onBookmark={reading.toggle}
      />
      <Contents
        chapters={chapters}
        currentId={reading.chapterId}
        bookmarks={reading.bookmarks}
        onRemoveBookmark={reading.remove}
      />
      <main className="column">
        {index >= 0 ? (
          <ChapterView
            chapter={chapters[index]}
            previous={chapters[index - 1]}
            next={chapters[index + 1]}
          />
        ) : (
          <p className="pending">Todavía no hay capítulos procesados.</p>
        )}
      </main>
    </div>
  );
}
