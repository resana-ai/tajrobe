import { act, fireEvent, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, it, vi } from "vitest";
import { HoursForm } from "@/app/[locale]/(app)/mentor/availability/hours-form";
import { formatter } from "@/lib/format";
import { MESSAGES, renderUI } from "@/test/intl";
import { Countdown, Refresh } from "./live";

const router = vi.hoisted(() => ({ refresh: vi.fn() }));
vi.mock("@/i18n/navigation", () => ({ useRouter: () => router }));
vi.mock("@/lib/mutations", () => ({ saveHours: vi.fn() }));

afterEach(() => {
  vi.useRealTimers();
  router.refresh.mockReset();
});

it.each(["fa", "en"] as const)("keeps the displayed calendar, digits and booking totals consistent in %s", (locale) => {
  const f = formatter(locale);
  const when = "2026-03-21T10:30:00Z";
  expect(f.toman(30000)).toBe(f.money(300000));
  expect(f.money({ amount: 300000 })).toBe(f.money(300000));
  expect(f.list([null, "A", "A", "", "B", undefined])).toBe(locale === "en" ? "A, B" : "A، B");
  expect(f.number(42)).toBe(f.digits("42"));
  expect(f.digits(42)).toBe(locale === "en" ? "42" : "۴۲");
  expect(f.percent(0.25)).toContain(f.digits(25));
  expect(f.percent(0.254, 1)).toContain(f.digits(25));
  expect([f.percent(null), f.money(null), f.date(null), f.dateTime(null), f.time(null)]).toEqual(Array(5).fill("—"));
  for (const value of [f.day(when), f.date(when), f.dateTime(when), f.time(when), f.zone("Asia/Tehran")]) {
    expect(value.length).toBeGreaterThan(1);
    expect(value).not.toContain("Invalid");
  }
});

it("preserves a draft break when switching between weekly and individual time ranges", async () => {
  const user = userEvent.setup();
  const { container } = renderUI(<HoursForm
    rules={[{ day: 0, start: "08:40:00", end: "12:00", buffer: 5, max: 3 }]} buffer={5} max={3} daysOff={[]}
  />, "en");
  const form = container.querySelector("form")!;
  const entries = (name: string) => new FormData(form).getAll(name);
  const edit = (next: string) => fireEvent.change(form.querySelector('[name="buffer_minutes"]:enabled')!, {
    target: { value: next },
  });
  expect(entries("rule_start")).toEqual(["08:40"]);
  edit("20");
  const toggle = screen.getByRole("checkbox");
  await user.click(toggle);
  expect(entries("buffer_minutes")).toEqual(["20"]);
  edit("12");
  await user.click(toggle);
  expect(entries("buffer_minutes")).toEqual(["20"]);
  await user.click(toggle);
  expect(entries("buffer_minutes")).toEqual(["12"]);
  expect(entries("daily_max_sessions")).toEqual(["3"]);
});

it.each(["fa", "en"] as const)("adds and removes a range without changing another day in %s", async (locale) => {
  const t = MESSAGES[locale].hours;
  const user = userEvent.setup();
  const { container } = renderUI(<HoursForm
    rules={[{ day: 0, start: "12:00", end: "14:30", max: 3 }]} buffer={15} max={2}
    daysOff={[{ date: "2027-04-01", reason: "Conference" }]}
  />, locale);
  const form = container.querySelector("form")!;
  const entries = (name: string) => new FormData(form).getAll(name);
  expect(screen.getByRole("checkbox")).toBeChecked();
  expect(entries("day_off_reason")).toEqual(["Conference"]);
  const initial = screen.getByDisplayValue("Conference").closest("li")!;
  await user.click(within(initial).getByRole("button"));
  expect(entries("day_off")).toEqual([]);
  const add = screen.getByRole("button", { name: t.add + ": " + t.days[1] });
  await user.click(add);
  expect(entries("rule_day")).toEqual(["0", "1"]);
  expect(entries("rule_start")).toEqual(["12:00", "17:00"]);
  const second = within(add.closest("li")!);
  const separator = locale === "en" ? ", " : "، ";
  const start = second.getByRole("combobox", { name: t.days[1] + separator + t.from });
  expect(second.getByRole("combobox", { name: t.days[1] + separator + t.to })).toHaveValue("20:00");
  fireEvent.change(start, { target: { value: "17:15" } });
  expect(entries("rule_start")).toEqual(["12:00", "17:15"]);
  await user.click(second.getByRole("button", { name: t.remove }));
  expect(entries("rule_day")).toEqual(["0"]);
  expect(entries("rule_end")).toEqual(["14:30"]);
});

it.each(["en", "fa"] as const)("releases the hold once at zero and stops its %s countdown", (locale) => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date("2026-08-10T11:45:00Z"));
  const view = renderUI(<Countdown until="2026-08-10T11:46:03Z" />, locale);
  expect(view.container).toHaveTextContent(locale === "en" ? "1:03" : "۱:۰۳");
  act(() => vi.advanceTimersByTime(63_000));
  expect(screen.getByRole("status")).toHaveTextContent(MESSAGES[locale].booking.over);
  act(() => vi.advanceTimersByTime(5000));
  expect(router.refresh).toHaveBeenCalledTimes(1);
});

it("stops checking external payment status after leaving the page", () => {
  vi.useFakeTimers();
  const view = renderUI(<Refresh />);
  act(() => vi.advanceTimersByTime(8000));
  expect(router.refresh).toHaveBeenCalledTimes(2);
  view.unmount();
  act(() => vi.advanceTimersByTime(4000));
  expect(router.refresh).toHaveBeenCalledTimes(2);
});
