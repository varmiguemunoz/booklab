import { Figure } from "../../core/components/Figure";
import { Skeleton } from "../../core/components/Skeleton";
import { formatDay, formatTokens, formatUsd } from "../../core/lib/format";
import { useUsage } from "../hooks/useUsage";
import type { Spend } from "../types";
import "../usage.css";

const NOTHING: Spend = { input: 0, cached: 0, output: 0, usd: 0 };

export function SpendSummary() {
  const usage = useUsage();
  if (usage.isPending) return <Skeleton className="spend-skeleton" />;
  if (!usage.data?.since) return null;

  const { total, by_task, since, prices_checked, unpriced_models } = usage.data;
  const translation = (by_task.convert ?? NOTHING).usd + (by_task.wrap ?? NOTHING).usd;
  const tutor = (by_task.tutor ?? NOTHING).usd + (by_task.embed ?? NOTHING).usd;

  return (
    <section className="spend" aria-label="Gasto en inteligencia artificial">
      <p className="spend-total">
        <span className="num">{formatUsd(total.usd)}</span>
        <span className="muted">gastados en IA</span>
      </p>
      <dl className="figures">
        <Figure label="Tokens de entrada" value={formatTokens(total.input)} />
        <Figure label="Tokens de salida" value={formatTokens(total.output)} />
        <Figure label="Traducción" value={formatUsd(translation)} />
        <Figure label="Tutor" value={formatUsd(tutor)} />
        <Figure label="Sugerencias" value={formatUsd((by_task.suggest ?? NOTHING).usd)} />
      </dl>
      <p className="muted spend-note">
        Estimación desde el {formatDay(since)}, con precios de OpenAI del{" "}
        {formatDay(prices_checked)}.
        {unpriced_models.length > 0 &&
          ` Sin precio para ${unpriced_models.join(", ")}: agrégalo en pricing.json.`}
      </p>
    </section>
  );
}
