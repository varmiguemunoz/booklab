import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { applyEvent, type Draft, startDraft } from "../lib/draft";
import { readingPosition } from "../lib/position";
import { ask, readEvents } from "../lib/stream";
import { tutorApi } from "../services/tutorApi";
import type { ChatMessage } from "../types";
import { chatsKey } from "./useChats";

export function useConversation(bookId: string, chatId: string) {
  const client = useQueryClient();
  const key = ["chat-messages", chatId];
  const messages = useQuery({ queryKey: key, queryFn: () => tutorApi.messages(chatId) });
  const [draft, setDraft] = useState<Draft | null>(null);

  async function send(question: string) {
    setDraft(startDraft(question));
    try {
      for await (const event of readEvents(await ask(chatId, question, readingPosition()))) {
        if (event.type === "done") {
          const asked: ChatMessage = { id: crypto.randomUUID(), role: "user", text: question };
          client.setQueryData<ChatMessage[]>(key, (old = []) => [...old, asked, event.message]);
          client.invalidateQueries({ queryKey: chatsKey(bookId) });
          setDraft(null);
          return;
        }
        setDraft((current) => current && applyEvent(current, event));
      }
    } catch (error) {
      const message = error instanceof Error ? error.message : "El tutor no pudo responder.";
      setDraft((current) => current && { ...current, error: message });
    }
  }

  return { messages, draft, send, sending: Boolean(draft && !draft.error) };
}
