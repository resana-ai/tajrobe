import { expect, it, vi } from "vitest";
import ProfilePage from "@/app/[locale]/(app)/mentor/page";
import { setAway } from "@/lib/mutations";
import { renderUI, translator } from "@/test/intl";

const fixture = vi.hoisted(() => ({ call: vi.fn(), locale: "fa" as "en" | "fa", stored: "" }));
vi.mock("@/lib/api/raw", () => ({ call: fixture.call }));
vi.mock("next/cache", () => ({ refresh: vi.fn() }));
vi.mock("next-intl/server", () => ({
  getLocale: async () => fixture.locale,
  setRequestLocale: vi.fn(),
  getTranslations: async (group: string) => translator(group, fixture.locale),
}));
vi.mock("@/i18n/navigation", () => ({ getPathname: vi.fn() }));
vi.mock("@/lib/session", () => ({ getMe: async () => ({ name: "Editor" }) }));
vi.mock("@/lib/mentor", () => ({
  myProfile: async () => ({
    display_name: "Editor", timezone: "Asia/Tehran", is_active: true,
    vacation_mode: true, vacation_return_date: fixture.stored,
  }),
}));
vi.mock("@/components/product-figure", () => ({ ProductFigure: () => null }));
vi.mock("@/components/refine", () => ({ Refine: () => null }));
vi.mock("@/app/[locale]/(app)/mentor/work-email", () => ({ WorkEmail: () => null }));

it.each(["fa", "en"] as const)("reopens the chosen day after Tehran midnight is serialized to UTC (%s)", async (locale) => {
  fixture.locale = locale;
  fixture.call.mockReset().mockResolvedValue({ response: { ok: true, status: 200 } });
  const choice = new FormData();
  choice.set("away", "on");
  choice.set("until", "2028-01-01");
  expect(await setAway(choice)).toMatchObject({ ok: true });
  const saved = fixture.call.mock.calls[0]![2].body;
  expect(saved).toEqual({ vacation_mode: true, vacation_return_date: "2027-12-31T20:30:00.000Z" });
  fixture.stored = saved.vacation_return_date;

  const profile = await ProfilePage({ params: Promise.resolve({ locale }), searchParams: Promise.resolve({}) });
  const { container } = renderUI(profile, locale);
  const field = container.querySelector<HTMLInputElement>('input[name="until"]')!;
  expect(field).toHaveValue("2028-01-01");
  expect(await setAway(new FormData(field.form!))).toMatchObject({ ok: true });
  expect(fixture.call).toHaveBeenLastCalledWith("PUT", "/v1/mentors/me", { body: saved });
});
