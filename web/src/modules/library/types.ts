import type { Book } from "../book/types";

export type LibraryBook = Book & { progress: number; cost: number };
