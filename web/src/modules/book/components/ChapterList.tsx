import { type FormEvent, useState } from "react";
import { useProcess, useQueueControl } from "../hooks/useProcessing";
import type { Book, Report } from "../types";
import { ActionBar } from "./ActionBar";
import { ChapterActions } from "./ChapterActions";
import { ChapterRow } from "./ChapterRow";

export function ChapterList({ book, report }: { book: Book; report?: Report }) {
  const [selected, setSelected] = useState(
    () => new Set(book.chapters.filter((chapter) => chapter.selected).map((chapter) => chapter.n)),
  );
  const process = useProcess(book.id);
  const queue = useQueueControl(book.id);
  const progressByChapter = new Map(
    (report?.chapters ?? []).map((progress) => [progress.n, progress]),
  );

  function toggle(chapterNumber: number) {
    const next = new Set(selected);
    if (next.has(chapterNumber)) next.delete(chapterNumber);
    else next.add(chapterNumber);
    setSelected(next);
  }

  function processSelection(event: FormEvent) {
    event.preventDefault();
    process.mutate([...selected]);
  }

  return (
    <form onSubmit={processSelection}>
      <ol className="chapters">
        <li className="chapter-row chapters-head" aria-hidden="true">
          <span />
          <span>Rel.</span>
          <span>Capítulo</span>
          <span>Páginas</span>
          <span>Estado</span>
          <span />
        </li>
        {book.chapters.map((chapter) => {
          const progress = progressByChapter.get(chapter.n);
          return (
            <ChapterRow
              key={chapter.n}
              chapter={chapter}
              checked={selected.has(chapter.n)}
              progress={progress}
              loading={!report}
              onToggle={() => toggle(chapter.n)}
              actions={<ChapterActions n={chapter.n} phase={progress?.phase} queue={queue} />}
            />
          );
        })}
      </ol>
      <ActionBar
        report={report}
        selectedCount={selected.size}
        sending={process.isPending || queue.isPending}
        sendError={process.error ?? queue.error}
      />
    </form>
  );
}
