import { expect, it } from "vitest";
import { historyPage } from "./history";

it("can reach older records without duplicating or skipping the lookahead item", () => {
  const all = Array.from({ length: 115 }, (_, index) => index);
  const shown: number[] = [];
  let cursor: string | undefined;
  do {
    const { query: { offset, limit }, read } = historyPage(cursor);
    const { items, next } = read(all.slice(offset, offset + limit));
    shown.push(...items);
    cursor = next;
  } while (cursor);
  expect(shown).toEqual(all);
  expect(historyPage().read(all.slice(0, 50)).next).toBeUndefined();
});

it.each(["-1", "1", "1.5", "NaN", "999999"])("ignores an invalid offset %s", cursor => {
  expect(historyPage(cursor).query.offset).toBe(0);
});
