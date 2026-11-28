import type { Source, TutorEvent } from "../types";

// An answer still being written: what the tutor said so far and what it is doing.
export type Draft = {
  question: string;
  text: string;
  searching: string[] | null;
  sources: Source[];
  error: string | null;
};

export const startDraft = (question: string): Draft => ({
  question,
  text: "",
  searching: null,
  sources: [],
  error: null,
});

export function applyEvent(draft: Draft, event: TutorEvent): Draft {
  switch (event.type) {
    case "text":
      return { ...draft, text: draft.text + event.text };
    case "searching":
      // Whatever the tutor wrote before searching was thinking aloud, not the answer.
      return { ...draft, text: "", searching: event.queries };
    case "sources":
      return { ...draft, sources: [...draft.sources, ...event.sources] };
    case "error":
      return { ...draft, error: event.message };
    default:
      return draft;
  }
}
