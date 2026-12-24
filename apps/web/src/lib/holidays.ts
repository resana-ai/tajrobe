import catalog from "./confirmed-holidays.json";

interface Release {
  year: number;
  source_sha256: string;
  review_reference: string;
  confirmed_day_count: number;
  dates: Record<string, string>;
}

const years: Record<string, Release> = catalog;
const persian = new Intl.DateTimeFormat("en-US-u-ca-persian", { year: "numeric", timeZone: "Asia/Tehran" });

/** Use the printed dates of the reviewed annual release. An unmarked day
 * in an unreviewed year carries no promise of availability. */
export function solarYear(date: Date): string {
  if (!Number.isFinite(date.getTime())) return "";
  return persian.formatToParts(date).find((part) => part.type === "year")?.value ?? "";
}

export function annual(year: string, data = years): Release | null {
  const item = data[year];
  if (!item || String(item.year) !== year || !/^[a-f0-9]{64}$/.test(item.source_sha256) || !item.review_reference) return null;
  if (!item.dates || !Number.isInteger(item.year) || item.year < 1400 || item.year > 1499) return null;
  const days = Object.entries(item.dates);
  if (days.length <= 10 || days.length !== item.confirmed_day_count) return null;
  for (const [iso, name] of days) {
    const day = new Date(iso);
    if (typeof name !== "string" || !name.trim() || solarYear(day) !== year || day.toISOString().slice(0, 10) !== iso) return null;
  }
  return item;
}

export const holidayDates = Object.keys(years).flatMap((year) => Object.keys(annual(year)?.dates ?? {}));
