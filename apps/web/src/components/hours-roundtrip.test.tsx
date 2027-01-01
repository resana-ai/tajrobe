import { act, fireEvent, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import HoursPage from "@/app/[locale]/(app)/mentor/availability/page";
import { formatter } from "@/lib/format";
import { MESSAGES, renderUI, translator } from "@/test/intl";

const fixture = vi.hoisted(() => ({ locale: "en" as "en" | "fa", read: vi.fn(), write: vi.fn() }));
vi.mock("@/lib/api/client", () => ({ api: async () => ({ GET: fixture.read }) }));
vi.mock("@/lib/api/raw", () => ({ call: fixture.write }));
vi.mock("@/lib/mentor", () => ({ mentorOnly: vi.fn() }));
vi.mock("@/lib/session", () => ({ getMe: vi.fn() }));
vi.mock("@/i18n/navigation", () => ({ getPathname: vi.fn() }));
vi.mock("@resana/ui/toast", () => ({ toast: vi.fn() }));
vi.mock("next/cache", () => ({ refresh: vi.fn() }));
vi.mock("next-intl/server", () => ({
  getLocale: async () => fixture.locale,
  getTranslations: async (name: string) => translator(name, fixture.locale),
  setRequestLocale: vi.fn(),
}));

const opening = {
  exception_date: "2028-01-03", is_available: true, start_time_local: "10:30", end_time_local: "13:15", reason: "Practice interviews",
};
const dayOff = { exception_date: "2028-01-05", is_available: false, reason: "Team workshop" };
const rule = { day_of_week: 0, start_time_local: "17:00", end_time_local: "20:00", buffer_minutes: 15, daily_max_sessions: 3 };
const ok = { status: 200, ok: true };

describe.each(["en", "fa"] as const)("weekly availability in %s", (locale) => {
  const show = async () => {
    const result = await HoursPage({ params: Promise.resolve({ locale }), searchParams: Promise.resolve({}) });
    return renderUI(result, locale);
  };
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date("2028-01-01T12:00:00Z"));
    fixture.locale = locale;
    fixture.read.mockReset().mockResolvedValue({
      data: { timezone: "Asia/Tehran", rules: [rule], exceptions: [opening, dayOff] }, response: ok,
    });
    fixture.write.mockReset().mockResolvedValue({ response: ok });
  });
  afterEach(() => { vi.useRealTimers(); });

  it("changes a weekly range without deleting one-off hours or reverting the visible edits", async () => {
    const view = await show();
    const form = view.container.querySelector("form")!;
    fireEvent.change(form.querySelector('[name="rule_start"]')!, { target: { value: "17:30" } });
    fireEvent.change(screen.getByDisplayValue(dayOff.reason), { target: { value: "Conference" } });
    await act(async () => { fireEvent.submit(form); });
    expect(fixture.write).toHaveBeenCalledWith("PUT", "/v1/mentors/me/availability", {
      body: {
        rules: [{ ...rule, start_time_local: "17:30" }],
        exceptions: expect.arrayContaining([opening, { ...dayOff, reason: "Conference" }]),
      },
    });
    const saved = fixture.write.mock.calls[0]![2].body;
    expect(saved.exceptions).toHaveLength(2);
    expect(new FormData(form).get("rule_start")).toBe("17:30");
    expect(screen.getByDisplayValue("Conference")).toBeInTheDocument();
    view.unmount();
    fixture.read.mockResolvedValue({ data: { timezone: "Asia/Tehran", ...saved }, response: ok });
    const reopened = await show();
    expect(new FormData(reopened.container.querySelector("form")!).get("rule_start")).toBe("17:30");
    expect(screen.getByDisplayValue("Conference")).toBeInTheDocument();
    expect(screen.getByText(opening.reason)).toBeVisible();
  });

  it("only replaces an opening with a day off after explicit removal", async () => {
    const user = userEvent.setup();
    const { container } = await show();
    const t = MESSAGES[locale].hours;
    const f = formatter(locale);
    const row = screen.getByText(opening.reason).closest("li")!;
    expect(row).toHaveTextContent(f.digits("10:30"));
    expect(row).toHaveTextContent(f.digits("13:15"));
    const picker = screen.getByRole("button", { name: t.offAdd });
    await user.click(picker);
    const date = () => document.querySelector<HTMLButtonElement>(`button[data-iso="${opening.exception_date}"]`)!;
    expect(date()).toBeDisabled();
    await user.keyboard("{Escape}");
    await user.click(within(row).getByRole("button", { name: t.remove + ": " + f.date(opening.exception_date) }));
    await user.click(picker);
    expect(date()).toBeEnabled();
    await user.click(date());
    expect(fixture.write).not.toHaveBeenCalled();
    await act(async () => { fireEvent.submit(container.querySelector("form")!); });
    expect(fixture.write.mock.calls[0]![2].body.exceptions).toEqual([
      { exception_date: opening.exception_date, is_available: false, reason: null }, dayOff,
    ]);
  });
});
