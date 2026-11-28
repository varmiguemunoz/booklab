import { postJson, request } from "../../core/lib/http";
import type { Chat, ChatMessage, IndexState } from "../types";

export const tutorApi = {
  indexState: (bookId: string) => request<IndexState>(`/books/${bookId}/tutor/index`),

  startIndex: (bookId: string) =>
    request<IndexState>(`/books/${bookId}/tutor/index`, { method: "POST" }),

  chats: (bookId: string) =>
    request<{ chats: Chat[] }>(`/books/${bookId}/chats`).then((body) => body.chats),

  createChat: (bookId: string) => request<Chat>(`/books/${bookId}/chats`, { method: "POST" }),

  renameChat: (chatId: string, title: string) =>
    request<Chat>(`/chats/${chatId}`, { ...postJson({ title }), method: "PATCH" }),

  deleteChat: (chatId: string) => request<void>(`/chats/${chatId}`, { method: "DELETE" }),

  messages: (chatId: string) =>
    request<{ messages: ChatMessage[] }>(`/chats/${chatId}/messages`).then((body) => body.messages),
};
