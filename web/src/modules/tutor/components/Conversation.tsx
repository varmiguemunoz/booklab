import { useEffect, useRef } from "react";
import { PageSkeleton } from "../../core/components/PageSkeleton";
import { useConversation } from "../hooks/useConversation";
import { Composer } from "./Composer";
import { DraftAnswer } from "./DraftAnswer";
import { Message } from "./Message";

const STARTERS = [
  "Explícame lo que estoy leyendo como si tuviera 10 años.",
  "Dame un ejemplo en código de lo que estoy leyendo.",
  "Hazme un diagrama de flujo de esta sección.",
];

type Props = { bookId: string; chatId: string; canAsk: boolean };

export function Conversation({ bookId, chatId, canAsk }: Props) {
  const { messages, draft, send, sending } = useConversation(bookId, chatId);
  const end = useRef<HTMLDivElement>(null);

  // Keeps the newest words in view while the answer is written.
  useEffect(() => {
    if (draft?.text || messages.data) end.current?.scrollIntoView({ block: "end" });
  }, [draft?.text, messages.data]);

  if (messages.isPending) return <PageSkeleton className="tutor-body" label="Cargando chat" />;
  if (messages.error) return <p className="error tutor-body">{messages.error.message}</p>;

  const empty = messages.data.length === 0 && !draft;
  return (
    <>
      <div className="tutor-body">
        {empty && (
          <div className="tutor-starters">
            <p className="muted">Pregunta lo que no entiendas. El tutor responde con el libro.</p>
            {STARTERS.map((starter) => (
              <button
                key={starter}
                type="button"
                className="starter"
                disabled={!canAsk}
                onClick={() => send(starter)}
              >
                {starter}
              </button>
            ))}
          </div>
        )}
        {messages.data.map((message) => (
          <Message key={message.id} message={message} />
        ))}
        {draft && <DraftAnswer draft={draft} onRetry={() => send(draft.question)} />}
        <div ref={end} />
      </div>
      <Composer
        onSend={send}
        disabled={!canAsk || sending}
        hint={canAsk ? undefined : "Espera a que termine de indexar el libro."}
      />
    </>
  );
}
