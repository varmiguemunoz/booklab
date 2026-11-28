import { chapterTitle } from "../../book/lib/chapterTitle";
import { chapterKey } from "../lib/reading";
import type { ReaderChapter } from "../types";
import { Html } from "./Html";
import { Pager } from "./Pager";

type Props = { chapter: ReaderChapter; previous?: ReaderChapter; next?: ReaderChapter };

export function ChapterView({ chapter, previous, next }: Props) {
  return (
    <article className="chapter" id={chapterKey(chapter)}>
      <header className="chapter-head">
        <p className="label">
          <span className="num">{chapter.minutes}</span> min de lectura
        </p>
        <h1>{chapterTitle(chapter)}</h1>
      </header>
      {chapter.sections.map((section) =>
        section.html ? (
          <Html
            as="section"
            key={section.anchor}
            id={section.anchor}
            className="content"
            html={section.html}
          />
        ) : (
          <section key={section.anchor} id={section.anchor} className="content">
            <p className="pending">Esta sección se está generando.</p>
          </section>
        ),
      )}
      {chapter.wrap && (
        <aside className="content chapter-wrap">
          <p className="label">Cierre del capítulo · Añadido por BookLab</p>
          <Html className="wrap-body" html={chapter.wrap} />
        </aside>
      )}
      <Pager previous={previous} next={next} />
    </article>
  );
}
