// Same localStorage keys as the first version, so saved reading progress survives.
const storageKey = (bookId: string, name: string) => `booklab:${bookId}:${name}`;

export function load<T>(bookId: string, name: string, fallback: T): T {
  const stored = localStorage.getItem(storageKey(bookId, name));
  return stored === null ? fallback : (JSON.parse(stored) as T);
}

export function save(bookId: string, name: string, value: unknown) {
  localStorage.setItem(storageKey(bookId, name), JSON.stringify(value));
}
