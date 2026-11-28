export type Spend = { input: number; cached: number; output: number; usd: number };

export type Usage = {
  since: string | null;
  prices_checked: string;
  unpriced_models: string[];
  total: Spend;
  by_task: Partial<Record<"suggest" | "convert" | "wrap" | "tutor" | "embed", Spend>>;
};
