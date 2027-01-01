import { act, fireEvent, screen } from "@testing-library/react";
import { beforeEach, expect, it, vi } from "vitest";
import { HoursForm } from "@/app/[locale]/(app)/mentor/availability/hours-form";
import { saveHours, setAway } from "@/lib/mutations";
import { MESSAGES, renderUI, translator } from "@/test/intl";

const fixture = vi.hoisted(() => ({ write: vi.fn(), refresh: vi.fn(), locale: "fa" as "en" | "fa" }));
vi.mock("@/lib/api/raw", () => ({ call: fixture.write }));
vi.mock("@/lib/session", () => ({ getMe: vi.fn() }));
vi.mock("@/i18n/navigation", () => ({ getPathname: vi.fn() }));
vi.mock("@resana/ui/toast", () => ({ toast: vi.fn() }));
vi.mock("next/cache", () => ({ refresh: fixture.refresh }));
vi.mock("next-intl/server", () => ({
  getLocale: async () => fixture.locale,
  getTranslations: async (name: string) => translator(name, fixture.locale),
}));

beforeEach(() => {
  fixture.locale = "fa";
  fixture.write.mockReset().mockResolvedValue({ response: { status: 200, ok: true } });
  fixture.refresh.mockClear();
});

it("sends an explicit null when an away mentor clears the return date", async () => {
  const data = new FormData();
  data.set("away", "on");
  data.set("until", "");
  expect(await setAway(data)).toMatchObject({ ok: true });
  const { body } = fixture.write.mock.calls[0]![2];
  expect(JSON.parse(JSON.stringify(body))).toEqual({ vacation_mode: true, vacation_return_date: null });
});

it("retains malformed Persian weekly limits until the mentor corrects them", async () => {
  const rules = [{ day: 1, start: "13:00", end: "17:00" }, { day: 4, start: "11:00", end: "14:00" }];
  const { container } = renderUI(<HoursForm rules={rules} buffer={15} max={4} daysOff={[]} />, "fa");
  const form = container.querySelector("form")!;
  const buffer = form.querySelector<HTMLInputElement>('[name="buffer_minutes"]')!;
  const limit = form.querySelector<HTMLInputElement>('[name="daily_max_sessions"]')!;
  fireEvent.change(buffer, { target: { value: "۱۲٫۵" } });
  fireEvent.change(limit, { target: { value: "۲ جلسه" } });
  await act(async () => { fireEvent.submit(form); });
  expect(fixture.write).not.toHaveBeenCalled();
  expect(fixture.refresh).not.toHaveBeenCalled();
  expect(screen.getByText(MESSAGES.fa.errors.invalid)).toBeVisible();
  expect(buffer).toHaveValue("۱۲٫۵");
  expect(limit).toHaveValue("۲ جلسه");
  expect(buffer).toHaveAccessibleDescription(/۶۰/);
  expect(limit).toHaveAccessibleDescription(/۱۲/);
  fireEvent.change(buffer, { target: { value: "۰" } });
  fireEvent.change(limit, { target: { value: "٢" } });
  await act(async () => { fireEvent.submit(form); });
  expect(fixture.write).toHaveBeenCalledTimes(1);
  expect(fixture.write.mock.calls[0]![2].body.rules).toMatchObject([
    { day_of_week: 1, buffer_minutes: 0, daily_max_sessions: 2 },
    { day_of_week: 4, buffer_minutes: 0, daily_max_sessions: 2 },
  ]);
  expect(limit).not.toHaveAttribute("aria-invalid", "true");
});

it.each(["fa", "en"] as const)("marks only the affected range after sorting days on the %s page", async (locale) => {
  fixture.locale = locale;
  const rules = [
    { day: 4, start: "09:00", end: "18:00", buffer: 30, max: 5 },
    { day: 0, start: "11:00", end: "15:00", buffer: 15, max: 3 },
  ];
  const { container } = renderUI(<HoursForm rules={rules} buffer={30} max={5} daysOff={[]} />, locale);
  const form = container.querySelector("form")!;
  const buffers = form.querySelectorAll<HTMLInputElement>('[name="buffer_minutes"]');
  const limits = form.querySelectorAll<HTMLInputElement>('[name="daily_max_sessions"]');
  fireEvent.change(buffers[1]!, { target: { value: "61" } });
  fireEvent.change(limits[0]!, { target: { value: "0" } });
  await act(async () => { fireEvent.submit(form); });
  expect(fixture.write).not.toHaveBeenCalled();
  expect(buffers[1]).toHaveAccessibleDescription(locale === "fa" ? /۶۰/ : /60/);
  expect(limits[0]).toHaveAccessibleDescription(locale === "fa" ? /۱۲/ : /12/);
  expect(buffers[0]).not.toHaveAttribute("aria-invalid", "true");
  expect(limits[1]).not.toHaveAttribute("aria-invalid", "true");
  fireEvent.change(buffers[1]!, { target: { value: "60" } });
  fireEvent.change(limits[0]!, { target: { value: "12" } });
  await act(async () => { fireEvent.submit(form); });
  expect(fixture.write.mock.calls[0]![2].body.rules).toMatchObject([
    { day_of_week: 0, buffer_minutes: 15, daily_max_sessions: 12 },
    { day_of_week: 4, buffer_minutes: 60, daily_max_sessions: 5 },
  ]);
});

it.each(["", "1e1", "۲٫۵", "12.1", "13", "۲,۱"])("rejects a malformed or out-of-range limit (%s) before saving", async (limit) => {
  const data = new FormData();
  data.set("rule_day", "0");
  data.set("rule_start", "11:00");
  data.set("rule_end", "18:00");
  data.set("buffer_minutes", "۵");
  data.set("daily_max_sessions", limit);
  expect(await saveHours(data)).toMatchObject({
    ok: false,
    error: { status: 422, fields: { daily_max_sessions: expect.any(String) } },
  });
  expect(fixture.write).not.toHaveBeenCalled();
});
