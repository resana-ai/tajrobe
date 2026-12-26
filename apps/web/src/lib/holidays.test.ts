import { describe, expect, it } from "vitest";
import { annual, solarYear } from "./holidays";

describe("Iranian holiday coverage", () => {
  it("assigns dates to their Solar Hijri year in Tehran", () => {
    expect(solarYear(new Date("2027-03-20T20:29:00Z"))).toBe("1405");
    expect(solarYear(new Date("2027-03-20T20:30:00Z"))).toBe("1406");
    expect(solarYear(new Date("bad"))).toBe("");
  });

  it("does not mistake a missing or incomplete list for an annual release", () => {
    const sample = {
      year: 1406,
      source_sha256: "a".repeat(64),
      review_reference: "synthetic",
      confirmed_day_count: 11,
      dates: Object.fromEntries(Array.from({ length: 11 }, (_, i) => ["2027-04-" + String(i + 1).padStart(2, "0"), "آزمایشی"])),
    };
    expect(annual("1406", {})).toBeNull();
    expect(annual("1406", { 1406: { ...sample, dates: {} } })).toBeNull();
    expect(annual("1406", { 1406: { ...sample, review_reference: "" } })).toBeNull();
    expect(annual("1407", { 1407: sample })).toBeNull();
    expect(annual("1406", { 1406: { ...sample, confirmed_day_count: 12 } })).toBeNull();
    for (const invalid of ["2027-04-31", "2028-04-01", "no date"]) {
      const dates = { ...sample.dates, [invalid]: "آزمایشی" };
      expect(annual("1406", { 1406: { ...sample, dates, confirmed_day_count: 12 } })).toBeNull();
    }
    expect(annual("1406", { 1406: sample })).toEqual(sample);
  });
});
