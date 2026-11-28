import type { ElementType } from "react";

type Props = { as?: ElementType; id?: string; className?: string; html: string };

// Section HTML comes from our own server (markdown-it with raw HTML turned off).
export function Html({ as: Tag = "div", html, ...props }: Props) {
  // biome-ignore lint/security/noDangerouslySetInnerHtml: trusted HTML rendered by render.py
  return <Tag {...props} dangerouslySetInnerHTML={{ __html: html }} />;
}
