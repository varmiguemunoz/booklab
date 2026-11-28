export type Usage = { input: number; output: number; usd: number };

export type Chat = { id: string; book_id: string; title: string; updated_at: string; usage: Usage };

export type Source = { label: string; anchor: string | null };

export type Spent = Usage & { cached: number };

export type ChatMessage =
  | { id: string; role: "user"; text: string }
  | { id: string; role: "tutor"; text: string; sources: Source[]; spent: Spent };

export type IndexState = {
  status: "idle" | "indexing" | "ready" | "error";
  done: number;
  total: number;
  chunks: number;
  error: string | null;
};

export type TutorEvent =
  | { type: "text"; text: string }
  | { type: "searching"; queries: string[] }
  | { type: "sources"; sources: Source[] }
  | { type: "done"; message: ChatMessage; chat: Chat }
  | { type: "error"; message: string };
