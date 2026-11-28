import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { isBusy } from "../lib/report";
import { bookApi } from "../services/bookApi";
import type { Report } from "../types";

const POLL_MS = 3000;

export const useReport = (id: string) =>
  useQuery({
    queryKey: ["report", id],
    queryFn: () => bookApi.report(id),
    refetchInterval: (query) => (isBusy(query.state.data) ? POLL_MS : false),
  });

export function useProcess(id: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (chapters: number[]) => bookApi.process(id, chapters),
    onSuccess: (report) => {
      client.setQueryData(["report", id], report);
      client.invalidateQueries({ queryKey: ["book", id] });
    },
  });
}

function useReportMutation(id: string, call: (chapter: number) => Promise<Report>) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: call,
    onSuccess: (report) => client.setQueryData(["report", id], report),
  });
}

// Everything that can happen to one chapter of the queue.
export function useQueueControl(id: string) {
  const regenerate = useReportMutation(id, (chapter) => bookApi.regenerate(id, chapter));
  const pause = useReportMutation(id, (chapter) => bookApi.pause(id, chapter));
  const resume = useReportMutation(id, (chapter) => bookApi.resume(id, chapter));
  const remove = useReportMutation(id, (chapter) => bookApi.removeFromQueue(id, chapter));
  const all = [regenerate, pause, resume, remove];

  return {
    regenerate: regenerate.mutate,
    pause: pause.mutate,
    resume: resume.mutate,
    remove: remove.mutate,
    isPending: all.some((mutation) => mutation.isPending),
    error: all.find((mutation) => mutation.error)?.error ?? null,
  };
}
