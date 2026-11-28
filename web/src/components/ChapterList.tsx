import { type FormEvent, useState } from "react";
import { useProcess, useRegenerate } from "../queries";
import type { Book, Report } from "../types";
import { ActionBar } from "./ActionBar";
import { ChapterRow } from "./ChapterRow";

export function ChapterList({ book, report }: { book: Book; report: Report }) {
  const [selected, setSelected] = useState(
    () => new Set(book.chapters.filter((chapter) => chapter.selected).map((chapter) => chapter.n)),
  );
  const process = useProcess(book.id);
  const regenerate = useRegenerate(book.id);
  const progressByChapter = new Map(report.chapters.map((progress) => [progress.n, progress]));

  function toggle(chapterNumber: number) {
    const next = new Set(selected);
    if (next.has(chapterNumber)) next.delete(chapterNumber);
    else next.add(chapterNumber);
    setSelected(next);
  }

  function confirmRegenerate(chapterNumber: number) {
    const question =
      "¿Regenerar este capítulo? Se borrará la versión actual y volverá a procesarse.";
    if (window.confirm(question)) regenerate.mutate(chapterNumber);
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
        </li>
        {book.chapters.map((chapter) => (
          <ChapterRow
            key={chapter.n}
            chapter={chapter}
            checked={selected.has(chapter.n)}
            progress={progressByChapter.get(chapter.n)}
            onToggle={() => toggle(chapter.n)}
            onRegenerate={() => confirmRegenerate(chapter.n)}
          />
        ))}
      </ol>
      <ActionBar
        report={report}
        selectedCount={selected.size}
        sending={process.isPending || regenerate.isPending}
        sendError={process.error ?? regenerate.error}
      />
    </form>
  );
}
