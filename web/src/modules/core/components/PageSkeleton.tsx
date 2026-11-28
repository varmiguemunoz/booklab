import { Skeleton } from "./Skeleton";

const LINES = ["a", "b", "c", "d", "e", "f"];

type Props = { label?: string; rows?: number; className?: string };

// Holds the place of a page while its chunk or its data loads.
export function PageSkeleton({ label = "Cargando", rows = 2, className = "" }: Props) {
  return (
    <div className={`page-skeleton ${className}`.trim()} role="status" aria-label={label}>
      <Skeleton width="45%" height="3rem" />
      {LINES.slice(0, rows).map((line) => (
        <Skeleton key={line} height="1rem" />
      ))}
    </div>
  );
}
