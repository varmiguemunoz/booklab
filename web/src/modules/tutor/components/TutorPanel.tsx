import { useState } from "react";
import { LuMessagesSquare, LuPlus, LuX } from "react-icons/lu";
import { IconButton } from "../../core/components/IconButton";
import { PageSkeleton } from "../../core/components/PageSkeleton";
import { useChats } from "../hooks/useChats";
import { useIndexing } from "../hooks/useIndexing";
import { ChatList } from "./ChatList";
import { Conversation } from "./Conversation";
import { IndexStatus } from "./IndexStatus";
import "../tutor.css";

type Props = { bookId: string; onClose: () => void };

// Moves focus into the panel once, so Escape and the keyboard work right away.
const focusOnOpen = (node: HTMLElement | null) => node?.focus();

export function TutorPanel({ bookId, onClose }: Props) {
  const chats = useChats(bookId);
  const indexing = useIndexing(bookId);
  const [chosen, setChosen] = useState<string | null>(null);
  const [listing, setListing] = useState(false);
  const current = chats.chats.data?.find((chat) => chat.id === chosen) ?? chats.chats.data?.[0];
  const canAsk = (indexing.state?.chunks ?? 0) > 0;

  const open = (chatId: string) => {
    setChosen(chatId);
    setListing(false);
  };
  const startChat = () => chats.create.mutate(undefined, { onSuccess: (chat) => open(chat.id) });

  return (
    <aside
      className="tutor"
      aria-label="Tutor del libro"
      tabIndex={-1}
      ref={focusOnOpen}
      onKeyDown={(event) => event.key === "Escape" && onClose()}
    >
      <header className="tutor-head">
        <IconButton
          icon={LuMessagesSquare}
          label="Ver chats"
          onClick={() => setListing(!listing)}
        />
        <h2 className="tutor-title">{listing ? "Chats" : (current?.title ?? "Tutor")}</h2>
        <IconButton
          icon={LuPlus}
          label="Nuevo chat"
          onClick={startChat}
          disabled={chats.create.isPending}
        />
        <IconButton icon={LuX} label="Cerrar tutor" onClick={onClose} />
      </header>
      <IndexStatus state={indexing.state} error={indexing.error} onRetry={indexing.retry} />
      {chats.chats.isPending && <PageSkeleton className="tutor-body" label="Cargando chats" />}
      {chats.chats.error && <p className="error tutor-body">{chats.chats.error.message}</p>}
      {chats.chats.data && (listing || !current) && (
        <>
          {!current && (
            <div className="tutor-body tutor-empty">
              <p>Tu tutor conoce este libro. Abre un chat y pregúntale lo que no entiendas.</p>
              <button type="button" className="button" onClick={startChat}>
                <LuPlus aria-hidden="true" /> Nuevo chat
              </button>
            </div>
          )}
          {current && <ChatList chats={chats} currentId={current.id} onOpen={open} />}
        </>
      )}
      {current && !listing && (
        <Conversation key={current.id} bookId={bookId} chatId={current.id} canAsk={canAsk} />
      )}
    </aside>
  );
}
