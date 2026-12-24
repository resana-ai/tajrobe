/** Fetch one lookahead item. Only the visible 50 records are passed to the client. */
const PAGE = 50;
const LAST = 100_000;

export function historyPage(cursor?: string) {
  const n = Number(cursor);
  const offset = Number.isInteger(n) && n > 0 && n <= LAST && n % PAGE === 0 ? n : 0;
  return {
    query: { limit: PAGE + 1, offset },
    read<T>(rows: T[]) {
      return {
        items: rows.slice(0, PAGE),
        next: rows.length > PAGE && offset < LAST ? String(offset + PAGE) : undefined,
      };
    },
  };
}
