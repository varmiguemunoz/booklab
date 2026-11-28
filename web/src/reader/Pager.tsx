import { chapterKey, chapterTitle } from "../reading";
import type { ReaderChapter } from "../types";

type Props = { previous?: ReaderChapter; next?: ReaderChapter };

export function Pager({ previous, next }: Props) {
  return (
    <nav className="pager">
      {previous && (
        <a href={`#${chapterKey(previous)}`} rel="prev">
          ← {chapterTitle(previous)}
        </a>
      )}
      {next && (
        <a href={`#${chapterKey(next)}`} rel="next">
          {chapterTitle(next)} →
        </a>
      )}
    </nav>
  );
}
