import { formatTokens, formatUsd } from "../../core/lib/format";
import type { ChatMessage, Source } from "../types";
import { Markdown } from "./Markdown";

export function Message({ message }: { message: ChatMessage }) {
  if (message.role === "user") return <Question text={message.text} />;
  const { input, output, usd } = message.spent;
  return (
    <div className="turn-answer">
      <Markdown text={message.text} />
      <Sources sources={message.sources} />
      <p className="turn-cost muted">
        <span className="num">{formatTokens(input + output)}</span> tokens ·{" "}
        <span className="num">{formatUsd(usd)}</span>
      </p>
    </div>
  );
}

export function Question({ text }: { text: string }) {
  return (
    <div className="turn-question">
      <Markdown text={text} />
    </div>
  );
}

export function Sources({ sources }: { sources: Source[] }) {
  const unique = [...new Map(sources.map((source) => [source.label, source])).values()];
  if (unique.length === 0) return null;
  return (
    <ol className="turn-sources">
      {unique.map((source) => (
        <li key={source.label}>
          {source.anchor ? <a href={`#${source.anchor}`}>{source.label}</a> : source.label}
        </li>
      ))}
    </ol>
  );
}
