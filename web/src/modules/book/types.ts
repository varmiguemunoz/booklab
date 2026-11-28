// Mirrors book.json and the JSON answers of the API.

export type Section = {
  n: number;
  title: string;
  start: number;
  end: number;
};

export type Chapter = {
  n: number;
  title: string;
  title_es?: string;
  start: number;
  end: number;
  relevance: number;
  why: string;
  selected: boolean;
  sections: Section[];
};

export type Book = {
  id: string;
  title: string;
  author: string;
  pages: number;
  scanned: boolean;
  goal: string;
  chapters: Chapter[];
};

export type Phase = "idle" | "queued" | "running" | "paused" | "done";

export type ChapterProgress = { n: number; done: number; total: number; phase: Phase };

export type Report = {
  chapters: ChapterProgress[];
  current: { chapter: number; section: number } | null;
  error: string | null;
};
