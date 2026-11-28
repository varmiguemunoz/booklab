import { lazy, Suspense, useState } from "react";
import { createPortal } from "react-dom";
import { LuGraduationCap } from "react-icons/lu";
import { PageSkeleton } from "../../core/components/PageSkeleton";

// The panel, Markdown and Mermaid download only when the reader opens the tutor.
const TutorPanel = lazy(() =>
  import("./TutorPanel").then((module) => ({ default: module.TutorPanel })),
);

export function TutorButton({ bookId }: { bookId: string }) {
  const [open, setOpen] = useState(false);

  return (
    <>
      <button
        type="button"
        className="tool"
        aria-expanded={open}
        title="Pregúntale al tutor sobre este libro"
        onClick={() => setOpen(!open)}
      >
        <LuGraduationCap aria-hidden="true" /> Tutor
      </button>
      {open &&
        createPortal(
          <Suspense fallback={<PageSkeleton className="tutor" label="Abriendo el tutor" />}>
            <TutorPanel bookId={bookId} onClose={() => setOpen(false)} />
          </Suspense>,
          document.body,
        )}
    </>
  );
}
