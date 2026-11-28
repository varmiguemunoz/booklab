import { useEffect, useId, useState } from "react";
import { Skeleton } from "../../core/components/Skeleton";
import { Html } from "../../reader/components/Html";

type MermaidApi = typeof import("mermaid").default;
let loading: Promise<MermaidApi> | null = null;

// Mermaid is heavy, so it is fetched the first time a diagram appears.
function loadMermaid(): Promise<MermaidApi> {
  loading ??= import("mermaid").then(({ default: mermaid }) => {
    mermaid.initialize({
      startOnLoad: false,
      securityLevel: "strict",
      theme: "base",
      fontFamily: "Fira Sans, sans-serif",
      themeVariables: {
        primaryColor: "#ece3d2",
        primaryBorderColor: "#a8470b",
        primaryTextColor: "#1c1830",
        lineColor: "#5b5470",
      },
    });
    return mermaid;
  });
  return loading;
}

export function Mermaid({ chart }: { chart: string }) {
  const id = `diagram-${useId().replace(/[^a-z0-9]/gi, "")}`;
  const [svg, setSvg] = useState("");
  const [failed, setFailed] = useState(false);

  // Rendering a diagram is work done by the Mermaid library outside React.
  useEffect(() => {
    let current = true;
    loadMermaid()
      .then((mermaid) => mermaid.render(id, chart))
      .then((result) => current && setSvg(result.svg))
      .catch(() => current && setFailed(true));
    return () => {
      current = false;
    };
  }, [id, chart]);

  if (failed) {
    return (
      <pre>
        <code>{chart}</code>
      </pre>
    );
  }
  if (!svg) return <Skeleton className="mermaid-skeleton" />;
  return <Html className="mermaid-chart" html={svg} />;
}
