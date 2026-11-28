// Mirrors book.json and the JSON answers of app.py.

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

export type LibraryBook = Book & { progress: number; cost: number };

export type Phase = "idle" | "queued" | "running" | "done";

export type ChapterProgress = { n: number; done: number; total: number; phase: Phase };

export type Report = {
  chapters: ChapterProgress[];
  current: { chapter: number; section: number } | null;
  error: string | null;
};

export type ReaderSection = Section & { anchor: string; html: string };

export type ReaderChapter = Omit<Chapter, "sections"> & {
  sections: ReaderSection[];
  wrap: string;
  minutes: number;
};

export type Bookmark = { anchor: string; title: string };

export type Spend = { input: number; cached: number; output: number; usd: number };

export type Usage = {
  since: string | null;
  prices_checked: string;
  unpriced_models: string[];
  total: Spend;
  by_task: Partial<Record<"suggest" | "convert" | "wrap", Spend>>;
};
