import { type FormEvent, useState } from "react";
import { LuPencil, LuTrash2 } from "react-icons/lu";
import { IconButton } from "../../core/components/IconButton";
import { formatUsd } from "../../core/lib/format";
import type { Chat } from "../types";

type Props = {
  chat: Chat;
  current: boolean;
  onOpen: () => void;
  onRename: (title: string) => void;
  onDelete: () => void;
};

export function ChatItem({ chat, current, onOpen, onRename, onDelete }: Props) {
  const [editing, setEditing] = useState(false);

  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const title = new FormData(event.currentTarget).get("title")?.toString().trim();
    if (title && title !== chat.title) onRename(title);
    setEditing(false);
  }

  function confirmDelete() {
    if (window.confirm(`¿Borrar el chat «${chat.title}»? No se puede deshacer.`)) onDelete();
  }

  if (editing) {
    return (
      <li className="chat-item">
        <form className="chat-rename" onSubmit={save}>
          <input
            name="title"
            aria-label="Nombre del chat"
            defaultValue={chat.title}
            maxLength={60}
            // biome-ignore lint/a11y/noAutofocus: the field appears because the reader asked to rename
            autoFocus
            onBlur={(event) => event.currentTarget.form?.requestSubmit()}
            onKeyDown={(event) => event.key === "Escape" && setEditing(false)}
          />
        </form>
      </li>
    );
  }
  return (
    <li className="chat-item" data-current={current || undefined}>
      <button type="button" className="chat-open" onClick={onOpen}>
        <span className="chat-title">{chat.title}</span>
        <span className="num muted">{formatUsd(chat.usage.usd)}</span>
      </button>
      <IconButton icon={LuPencil} label="Renombrar chat" onClick={() => setEditing(true)} />
      <IconButton icon={LuTrash2} label="Borrar chat" onClick={confirmDelete} />
    </li>
  );
}
