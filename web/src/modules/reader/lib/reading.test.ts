import { describe, expect, it } from "vitest";
import type { ReaderChapter } from "../types";
import { chapterIdOf, readingPercent, withBookmark, withoutBookmark } from "./reading";

const chapter = (n: number) => ({ n }) as ReaderChapter;
const chapters = [chapter(3), chapter(6)];

describe("reading", () => {
  it("finds the chapter of an anchor, or falls back to the first one", () => {
    expect(chapterIdOf("c6-s2", chapters)).toBe("c6");
    expect(chapterIdOf("c9", chapters)).toBe("c3");
    expect(chapterIdOf("", chapters)).toBe("c3");
  });

  it("averages how far each chapter was read", () => {
    expect(readingPercent({ c3: 1, c6: 0.5 }, chapters)).toBe(75);
    expect(readingPercent({}, [])).toBe(0);
  });

  it("keeps one bookmark per section, the newest last", () => {
    const saved = [
      { anchor: "c3-s1", title: "Tipos" },
      { anchor: "c6-s2", title: "Punteros" },
    ];
    expect(withBookmark(saved, { anchor: "c3-s1", title: "Tipos de datos" })).toEqual([
      { anchor: "c6-s2", title: "Punteros" },
      { anchor: "c3-s1", title: "Tipos de datos" },
    ]);
  });

  it("removes a bookmark by anchor and ignores unknown anchors", () => {
    const saved = [
      { anchor: "c3-s1", title: "Tipos" },
      { anchor: "c6-s2", title: "Punteros" },
    ];
    expect(withoutBookmark(saved, "c3-s1")).toEqual([{ anchor: "c6-s2", title: "Punteros" }]);
    expect(withoutBookmark(saved, "c9-s9")).toEqual(saved);
  });
});
