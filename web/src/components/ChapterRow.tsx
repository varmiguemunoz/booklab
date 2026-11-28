import { chapterTitle } from "../reading";
import { phaseText } from "../report";
import type { Chapter, ChapterProgress } from "../types";

type Props = {
  chapter: Chapter;
  checked: boolean;
  progress?: ChapterProgress;
  onToggle: () => void;
  onRegenerate: () => void;
};

export function ChapterRow({ chapter, checked, progress, onToggle, onRegenerate }: Props) {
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
        {progress && phaseText(progress)}
        {progress?.phase === "done" && (
          <button type="button" className="text-button" onClick={onRegenerate}>
            Regenerar
          </button>
        )}
      </span>
    </li>
  );
}
