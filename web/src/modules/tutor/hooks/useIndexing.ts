import { useQuery } from "@tanstack/react-query";
import { tutorApi } from "../services/tutorApi";

const POLL_MS = 1500;

// Opening the tutor indexes whatever changed in the book, then follows the progress.
export function useIndexing(bookId: string) {
  const started = useQuery({
    queryKey: ["tutor-index-start", bookId],
    queryFn: () => tutorApi.startIndex(bookId),
    staleTime: Number.POSITIVE_INFINITY,
    refetchOnWindowFocus: false,
  });
  const progress = useQuery({
    queryKey: ["tutor-index", bookId],
    queryFn: () => tutorApi.indexState(bookId),
    enabled: started.isSuccess,
    initialData: started.data,
    refetchInterval: (query) => (query.state.data?.status === "indexing" ? POLL_MS : false),
  });

  return {
    state: progress.data,
    error: started.error ?? progress.error,
    retry: () => started.refetch(),
  };
}
