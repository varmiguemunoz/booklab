import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { tutorApi } from "../services/tutorApi";

export const chatsKey = (bookId: string) => ["chats", bookId];

export function useChats(bookId: string) {
  const client = useQueryClient();
  const refresh = () => client.invalidateQueries({ queryKey: chatsKey(bookId) });

  const chats = useQuery({ queryKey: chatsKey(bookId), queryFn: () => tutorApi.chats(bookId) });
  const create = useMutation({ mutationFn: () => tutorApi.createChat(bookId), onSuccess: refresh });
  const rename = useMutation({
    mutationFn: ({ id, title }: { id: string; title: string }) => tutorApi.renameChat(id, title),
    onSuccess: refresh,
  });
  const remove = useMutation({ mutationFn: tutorApi.deleteChat, onSuccess: refresh });

  return { chats, create, rename, remove };
}
