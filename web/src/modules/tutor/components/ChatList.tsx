import type { useChats } from "../hooks/useChats";
import { ChatItem } from "./ChatItem";

type Props = {
  chats: ReturnType<typeof useChats>;
  currentId?: string;
  onOpen: (chatId: string) => void;
};

export function ChatList({ chats, currentId, onOpen }: Props) {
  const error = chats.rename.error ?? chats.remove.error;
  return (
    <div className="tutor-body">
      {error && <p className="error">{error.message}</p>}
      <ul className="chat-list">
        {chats.chats.data?.map((chat) => (
          <ChatItem
            key={chat.id}
            chat={chat}
            current={chat.id === currentId}
            onOpen={() => onOpen(chat.id)}
            onRename={(title) => chats.rename.mutate({ id: chat.id, title })}
            onDelete={() => chats.remove.mutate(chat.id)}
          />
        ))}
      </ul>
    </div>
  );
}
