import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";
import { MatchForm } from "@/app/[locale]/(public)/mentors/match-form";
import { MESSAGES, renderUI } from "@/test/intl";

const suggestMentors = vi.hoisted(() => vi.fn());
vi.mock("@/lib/mutations", () => ({ suggestMentors }));
vi.mock("@/i18n/navigation", () => ({ Link: "a" }));

beforeEach(() => {
  suggestMentors.mockReset();
});

it.each(["en", "fa"] as const)("keeps the %s goal and budget when comparing mentors or starting over", async (locale) => {
  const user = userEvent.setup();
  const t = MESSAGES[locale].match;
  const why = "Designed reliable systems at scale";
  suggestMentors.mockResolvedValueOnce({ ok: true, data: { matches: [
    {
      mentor: { id: "mentor-one", display_name: "Ray", headline: "Systems" },
      match_reasons: [
        { code: "skill", value: "Go" },
        { code: "next_time", value: "2027-01-06T16:00:00Z" },
        { code: "other", value: "Cloud" },
      ],
    },
    {
      mentor: { id: "mentor-two", display_name: "Kit", headline: "Engineering management" },
      match_reasons: [{ code: "other", value: "hidden duplicate" }],
      explanation: why,
    },
  ] } }).mockResolvedValueOnce({ ok: true, data: { matches: [] } });
  const { container } = renderUI(<MatchForm skill="Go" />, locale);
  const goal = container.querySelector("textarea")!;
  const budget = container.querySelector<HTMLInputElement>('[name="max_budget_toman"]')!;
  expect(screen.getByDisplayValue("Go")).toBeVisible();
  expect(screen.getByRole("combobox")).toHaveValue(locale);
  await user.type(goal, "Engineering leadership");
  await user.type(budget, locale === "en" ? "25000" : "۲۵۰۰۰");
  await user.selectOptions(screen.getByRole("combobox"), "any");
  const find = screen.getByRole("button", { name: t.find });
  await user.click(find);
  expect(await screen.findByRole("link", { name: "Ray" })).toHaveAttribute("href", "/mentors/mentor-one");
  expect(screen.getByText(/Cloud/)).toHaveTextContent("Go");
  expect(screen.getByText(why)).toBeVisible();
  expect(screen.queryByText(/hidden duplicate/)).toBeNull();
  const draft = suggestMentors.mock.calls[0]![0] as FormData;
  expect(draft.get("skill")).toBe("Go");
  expect(draft.get("language")).toBe("any");
  expect(draft.get("max_budget_toman")).toBe(budget.value);
  expect(goal).toHaveValue("Engineering leadership");
  await user.click(find);
  expect(await screen.findByText(t.none)).toBeVisible();
  expect(screen.queryByRole("link")).toBeNull();
  expect(goal).toHaveValue("Engineering leadership");
});
