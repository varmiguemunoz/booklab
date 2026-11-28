import type { ReactNode } from "react";
import { Skeleton } from "../../core/components/Skeleton";
import { chapterTitle } from "../lib/chapterTitle";
import { phaseText } from "../lib/report";
import type { Chapter, ChapterProgress } from "../types";

type Props = {
  chapter: Chapter;
  checked: boolean;
  progress?: ChapterProgress;
  loading: boolean;
  onToggle: () => void;
  actions: ReactNode;
};

export function ChapterRow({ chapter, checked, progress, loading, onToggle, actions }: Props) {
  const id = `ch${chapter.n}`;

  return (
    <li className="chapter-row">
      <input type="checkbox" id={id} checked={checked} onChange={onToggle} />
      <span
        className="num relevance"
        data-level={chapter.relevance}
        title={`Relevancia ${chapter.relevance} de 5`}
      >
        {chapter.relevance || "·"}
      </span>
      <label htmlFor={id}>
        <span className="chapter-title">{chapterTitle(chapter)}</span>
        {chapter.why && <span className="why">{chapter.why}</span>}
      </label>
      <span className="num muted">
        p. {chapter.start}–{chapter.end}
      </span>
      <span className="phase" data-phase={progress?.phase}>
        {loading ? <Skeleton width="4.5rem" height="0.75rem" /> : progress && phaseText(progress)}
      </span>
      <span className="row-actions">{actions}</span>
    </li>
  );
}
