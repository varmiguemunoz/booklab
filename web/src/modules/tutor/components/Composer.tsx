import { type FormEvent, type KeyboardEvent, useState } from "react";
import { LuSendHorizontal } from "react-icons/lu";
import { Markdown } from "./Markdown";

type Props = { onSend: (text: string) => void; disabled: boolean; hint?: string };

export function Composer({ onSend, disabled, hint }: Props) {
  const [text, setText] = useState("");
  const [preview, setPreview] = useState(false);
  const ready = !disabled && text.trim().length > 0;

  function submit(event?: FormEvent) {
    event?.preventDefault();
    if (!ready) return;
    onSend(text.trim());
    setText("");
    setPreview(false);
  }

  function sendWithShortcut(event: KeyboardEvent) {
    if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) submit();
  }

  return (
    <form className="composer" onSubmit={submit}>
      <div className="composer-modes">
        <button type="button" aria-pressed={!preview} onClick={() => setPreview(false)}>
          Escribir
        </button>
        <button type="button" aria-pressed={preview} onClick={() => setPreview(true)}>
          Vista previa
        </button>
      </div>
      {preview ? (
        <div className="composer-preview">
          <Markdown text={text || "*Nada que mostrar todavía.*"} live />
        </div>
      ) : (
        <textarea
          aria-label="Tu pregunta"
          placeholder="Pregunta lo que quieras. Admite markdown: `código`, bloques ``` y listas."
          rows={3}
          value={text}
          onChange={(event) => setText(event.target.value)}
          onKeyDown={sendWithShortcut}
        />
      )}
      <div className="composer-foot">
        <span className="muted">{hint ?? "⌘ + Enter para enviar"}</span>
        <button type="submit" className="button" disabled={!ready}>
          <LuSendHorizontal aria-hidden="true" /> Preguntar
        </button>
      </div>
    </form>
  );
}
