import type { ChapterProgress, Report } from "./types";

export function isBusy(report: Report | undefined): boolean {
  return Boolean(report?.chapters.some((c) => c.phase === "queued" || c.phase === "running"));
}

export function hasReadyChapters(report: Report): boolean {
  return report.chapters.some((chapter) => chapter.done > 0);
}

export function phaseText(progress: ChapterProgress): string {
  if (progress.phase === "queued") return "En cola";
  if (progress.phase === "done") return "Listo";
  return progress.done ? `${progress.done} de ${progress.total}` : "Pendiente";
}

export function statusText(report: Report): string {
  if (report.error) return report.error;
  if (!report.current) return "";
  return `Capítulo ${report.current.chapter} · sección ${report.current.section}`;
}
