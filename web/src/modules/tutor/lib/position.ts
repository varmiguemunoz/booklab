import { visibleSection } from "../../reader/lib/position";

// Where the reader is right now, so the tutor can start from there.
export function readingPosition(): string {
  const chapter = document.querySelector<HTMLElement>("article.chapter");
  if (!chapter) return "";
  const title = chapter.querySelector("h1")?.textContent ?? "";
  const section = visibleSection(chapter.id)?.title;
  return [title, section !== title ? section : ""].filter(Boolean).join(" · ");
}
