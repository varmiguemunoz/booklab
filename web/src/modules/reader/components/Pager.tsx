import { LuChevronLeft, LuChevronRight } from "react-icons/lu";
import { chapterTitle } from "../../book/lib/chapterTitle";
import { chapterKey } from "../lib/reading";
import type { ReaderChapter } from "../types";

type Props = { previous?: ReaderChapter; next?: ReaderChapter };

export function Pager({ previous, next }: Props) {
  return (
    <nav className="pager">
      {previous && (
        <a href={`#${chapterKey(previous)}`} rel="prev">
          <LuChevronLeft aria-hidden="true" /> {chapterTitle(previous)}
        </a>
      )}
      {next && (
        <a href={`#${chapterKey(next)}`} rel="next">
          {chapterTitle(next)} <LuChevronRight aria-hidden="true" />
        </a>
      )}
    </nav>
  );
}
