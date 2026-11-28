type Props = { width?: string; height?: string; className?: string };

// A grey block that holds the place of content still loading.
export function Skeleton({ width, height, className = "" }: Props) {
  return (
    <span className={`skeleton ${className}`.trim()} style={{ width, height }} aria-hidden="true" />
  );
}
