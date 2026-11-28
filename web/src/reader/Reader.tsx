import { chapterKey } from "../reading";
import type { Book, ReaderChapter } from "../types";
import { ChapterView } from "./ChapterView";
import { Contents } from "./Contents";
import { TopBar } from "./TopBar";
import { useReadingState } from "./useReadingState";

type Props = { book: Book; chapters: ReaderChapter[]; homeHref?: string };

// Shared by the app and the exported file: it never fetches, it only shows what it is given.
export function Reader({ book, chapters, homeHref }: Props) {
  const reading = useReadingState(book.id, chapters);
  const index = chapters.findIndex((chapter) => chapterKey(chapter) === reading.chapterId);

  return (
    <div className="reader">
      <TopBar
        title={book.title}
        homeHref={homeHref}
        percent={reading.percent}
        onBookmark={reading.addBookmark}
      />
      <Contents chapters={chapters} currentId={reading.chapterId} bookmarks={reading.bookmarks} />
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
