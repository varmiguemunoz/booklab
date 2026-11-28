import { describe, expect, it } from "vitest";
import type { Report } from "../types";
import { isBusy, phaseText, statusText } from "./report";

const report: Report = {
  chapters: [
    { n: 3, done: 0, total: 4, phase: "queued" },
    { n: 6, done: 2, total: 5, phase: "running" },
  ],
  current: { chapter: 6, section: 3 },
  error: null,
};

describe("report", () => {
  it("is busy while any chapter is queued or running", () => {
    expect(isBusy(report)).toBe(true);
    const finished: Report = {
      chapters: [{ n: 3, done: 4, total: 4, phase: "done" }],
      current: null,
      error: null,
    };
    expect(isBusy(finished)).toBe(false);
  });

  it("stays busy while a paused chapter finishes its current section", () => {
    const pausing: Report = { ...report, chapters: [{ n: 6, done: 2, total: 5, phase: "paused" }] };
    expect(isBusy(pausing)).toBe(true);
    expect(isBusy({ ...pausing, current: null })).toBe(false);
  });

  it("describes each chapter in words", () => {
    expect(phaseText(report.chapters[0])).toBe("En cola");
    expect(phaseText({ n: 1, done: 2, total: 5, phase: "idle" })).toBe("2 de 5");
    expect(phaseText({ n: 1, done: 0, total: 5, phase: "idle" })).toBe("Pendiente");
    expect(phaseText({ n: 1, done: 5, total: 5, phase: "done" })).toBe("Listo");
    expect(phaseText({ n: 1, done: 0, total: 5, phase: "paused" })).toBe("En pausa");
    expect(phaseText({ n: 1, done: 2, total: 5, phase: "paused" })).toBe("En pausa · 2 de 5");
  });

  it("says what is converting now, or the last error", () => {
    expect(statusText(report)).toBe("Capítulo 6 · sección 3");
    expect(statusText({ ...report, error: "Capítulo 3: sin clave" })).toBe("Capítulo 3: sin clave");
  });
});
