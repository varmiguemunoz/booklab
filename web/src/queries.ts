import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "./api";
import { isBusy } from "./report";
import { navigate } from "./router";

const POLL_MS = 3000;

export const useBooks = () => useQuery({ queryKey: ["books"], queryFn: api.books });

export const useBook = (id: string) =>
  useQuery({ queryKey: ["book", id], queryFn: () => api.book(id) });

export const useUsage = () => useQuery({ queryKey: ["usage"], queryFn: api.usage });

export const useChapters = (id: string) =>
  useQuery({ queryKey: ["chapters", id], queryFn: () => api.chapters(id) });

export const useReport = (id: string) =>
  useQuery({
    queryKey: ["report", id],
    queryFn: () => api.report(id),
    refetchInterval: (query) => (isBusy(query.state.data) ? POLL_MS : false),
  });

export function useImportBook() {
  return useMutation({
    mutationFn: api.importBook,
    onSuccess: (book) => navigate(`/books/${book.id}`),
  });
}

export function useSuggest(id: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (goal: string) => api.suggest(id, goal),
    onSuccess: (book) => client.setQueryData(["book", id], book),
  });
}

export function useProcess(id: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (chapters: number[]) => api.process(id, chapters),
    onSuccess: (report) => {
      client.setQueryData(["report", id], report);
      client.invalidateQueries({ queryKey: ["book", id] });
    },
  });
}

export function useRegenerate(id: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (chapter: number) => api.regenerate(id, chapter),
    onSuccess: (report) => client.setQueryData(["report", id], report),
  });
}
