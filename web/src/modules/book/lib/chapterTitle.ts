export function chapterTitle(chapter: { title: string; title_es?: string }): string {
  return chapter.title_es || chapter.title;
}
