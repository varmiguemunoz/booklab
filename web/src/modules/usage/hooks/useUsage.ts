import { useQuery } from "@tanstack/react-query";
import { request } from "../../core/lib/http";
import type { Usage } from "../types";

export const useUsage = () =>
  useQuery({ queryKey: ["usage"], queryFn: () => request<Usage>("/usage") });
