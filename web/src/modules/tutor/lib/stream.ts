import { postJson } from "../../core/lib/http";
import type { TutorEvent } from "../types";

export function ask(chatId: string, text: string, position: string): Promise<Response> {
  return fetch(`/api/chats/${chatId}/messages`, postJson({ text, position }));
}

// Yields the server-sent events of one answer as they arrive, however the bytes are split.
export async function* readEvents(response: Response): AsyncGenerator<TutorEvent> {
  if (!response.ok || !response.body) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error ?? "El tutor no pudo responder. Vuelve a intentarlo.");
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) return;
    buffer += value;
    const blocks = buffer.split("\n\n");
    buffer = blocks.pop() ?? "";
    for (const block of blocks) {
      const event = parseEvent(block);
      if (event) yield event;
    }
  }
}

export function parseEvent(block: string): TutorEvent | null {
  const lines = block.split("\n").filter((line) => line.startsWith("data: "));
  const data = lines.map((line) => line.slice("data: ".length)).join("\n");
  return data ? (JSON.parse(data) as TutorEvent) : null;
}
