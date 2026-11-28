import { useMutation, useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { paths } from "../../core/lib/paths";
import { libraryApi } from "../services/libraryApi";

export const useBooks = () => useQuery({ queryKey: ["books"], queryFn: libraryApi.books });

export function useImportBook() {
  const navigate = useNavigate();
  return useMutation({
    mutationFn: libraryApi.importBook,
    onSuccess: (book) => navigate(paths.book(book.id)),
  });
}
