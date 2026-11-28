import type { Chapter, Section } from "../book/types";

// The reader only needs to know which book it shows.
export type ReaderBook = { id: string; title: string };

export type ReaderSection = Section & { anchor: string; html: string };

export type ReaderChapter = Omit<Chapter, "sections"> & {
  sections: ReaderSection[];
  wrap: string;
  minutes: number;
};

export type Bookmark = { anchor: string; title: string };
