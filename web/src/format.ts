const dollars = new Intl.NumberFormat("es-CO", {
  style: "currency",
  currency: "USD",
  currencyDisplay: "narrowSymbol",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const compact = new Intl.NumberFormat("es-CO", { notation: "compact", maximumFractionDigits: 1 });

export function formatUsd(amount: number): string {
  return amount > 0 && amount < 0.01 ? "< $0,01" : dollars.format(amount);
}

export const formatTokens = (count: number) => compact.format(count);

export function formatDay(isoDate: string): string {
  const dateOnly = isoDate.length === 10;
  const date = new Date(dateOnly ? `${isoDate}T12:00:00` : isoDate);
  return date.toLocaleDateString("es-CO", { day: "numeric", month: "short", year: "numeric" });
}
