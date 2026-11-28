import { describe, expect, it } from "vitest";
import { applyEvent, startDraft } from "./draft";
import { parseEvent, readEvents } from "./stream";

function streamOf(...parts: string[]): Response {
  const body = new ReadableStream({
    start(controller) {
      for (const part of parts) controller.enqueue(new TextEncoder().encode(part));
      controller.close();
    },
  });
  return new Response(body, { status: 200 });
}

describe("tutor stream", () => {
  it("reads events even when the bytes split them", async () => {
    const response = streamOf(
      'data: {"type":"text","te',
      'xt":"Hola"}\n\ndata: {"type":"te',
      'xt","text":"!"}\n\n',
    );
    const events = [];
    for await (const event of readEvents(response)) events.push(event);
    expect(events).toEqual([
      { type: "text", text: "Hola" },
      { type: "text", text: "!" },
    ]);
  });

  it("ignores blocks without data", () => {
    expect(parseEvent(": keep-alive")).toBeNull();
  });

  it("explains a refused question", async () => {
    const refused = new Response(JSON.stringify({ error: "Escribe una pregunta." }), {
      status: 400,
    });
    await expect(readEvents(refused).next()).rejects.toThrow("Escribe una pregunta.");
  });

  it("drops the thinking aloud once the tutor starts searching", () => {
    let draft = applyEvent(startDraft("¿?"), { type: "text", text: "Busco…" });
    draft = applyEvent(draft, { type: "searching", queries: ["puntero"] });
    draft = applyEvent(draft, { type: "sources", sources: [{ label: "Cap. 5", anchor: null }] });
    draft = applyEvent(draft, { type: "text", text: "Es una dirección." });
    expect(draft).toMatchObject({ text: "Es una dirección.", searching: ["puntero"] });
    expect(draft.sources).toHaveLength(1);
  });
});
