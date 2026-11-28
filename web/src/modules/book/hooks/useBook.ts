import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { bookApi } from "../services/bookApi";

export const useBook = (id: string) =>
  useQuery({ queryKey: ["book", id], queryFn: () => bookApi.book(id) });

export function useSuggest(id: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (goal: string) => bookApi.suggest(id, goal),
    onSuccess: (book) => client.setQueryData(["book", id], book),
  });
}
