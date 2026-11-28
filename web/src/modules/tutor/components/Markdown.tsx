import type { Element, ElementContent } from "hast";
import type { ComponentProps } from "react";
import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import remarkGfm from "remark-gfm";
import { Mermaid } from "./Mermaid";
import "../markdown.css";

type Props = { text: string; live?: boolean };

// Chat markdown: GitHub tables and lists, highlighted code and Mermaid diagrams.
export function Markdown({ text, live = false }: Props) {
  return (
    <div className="content tutor-markdown">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[[rehypeHighlight, { plainText: ["mermaid"] }]]}
        components={{ pre: (props) => <Pre {...props} live={live} />, a: Link }}
      >
        {text}
      </ReactMarkdown>
    </div>
  );
}

function Pre({ node, live, ...props }: ComponentProps<"pre"> & { node?: Element; live: boolean }) {
  const code = node?.children[0];
  const isMermaid =
    code?.type === "element" && String(code.properties.className).includes("mermaid");
  // A diagram still being written would not parse, so it stays as code until the answer ends.
  if (isMermaid && !live) return <Mermaid chart={textOf(code)} />;
  return <pre {...props} />;
}

function Link({ node, href = "", ...props }: ComponentProps<"a"> & { node?: Element }) {
  const external = /^https?:/.test(href);
  return <a href={href} {...(external && { target: "_blank", rel: "noreferrer" })} {...props} />;
}

function textOf(node: ElementContent): string {
  if (node.type === "text") return node.value;
  return node.type === "element" ? node.children.map(textOf).join("") : "";
}
