import type { ChapterProgress, Report } from "../types";

export function isBusy(report: Report | undefined): boolean {
  const working = report?.chapters.some((c) => c.phase === "queued" || c.phase === "running");
  // A paused chapter still finishes the section it was converting.
  return Boolean(working || report?.current);
}

export function hasReadyChapters(report: Report): boolean {
  return report.chapters.some((chapter) => chapter.done > 0);
}

export function phaseText(progress: ChapterProgress): string {
  if (progress.phase === "queued") return "En cola";
  if (progress.phase === "paused") {
    return progress.done ? `En pausa · ${progress.done} de ${progress.total}` : "En pausa";
  }
  if (progress.phase === "done") return "Listo";
  return progress.done ? `${progress.done} de ${progress.total}` : "Pendiente";
}

export function statusText(report: Report): string {
  if (report.error) return report.error;
  if (!report.current) return "";
  return `Capítulo ${report.current.chapter} · sección ${report.current.section}`;
}
