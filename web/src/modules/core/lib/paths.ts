// Every URL of the app lives here, so no component writes a path by hand.
export const paths = {
  library: "/",
  book: (bookId: string) => `/books/${bookId}`,
  reader: (bookId: string) => `/books/${bookId}/read`,
};
