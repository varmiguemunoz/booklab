import { describe, expect, it } from "vitest";
import { chapterTitle } from "./chapterTitle";

describe("chapterTitle", () => {
  it("prefers the Spanish chapter title", () => {
    expect(chapterTitle({ title: "Pointers", title_es: "Punteros" })).toBe("Punteros");
    expect(chapterTitle({ title: "Pointers" })).toBe("Pointers");
  });
});
