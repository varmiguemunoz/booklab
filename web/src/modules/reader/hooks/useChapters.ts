import { useQuery } from "@tanstack/react-query";
import { request } from "../../core/lib/http";
import type { ReaderChapter } from "../types";

export const useChapters = (id: string) =>
  useQuery({
    queryKey: ["chapters", id],
    queryFn: () => request<ReaderChapter[]>(`/books/${id}/chapters`),
  });
