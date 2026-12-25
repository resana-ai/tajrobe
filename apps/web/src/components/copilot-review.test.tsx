import { render, screen } from "@testing-library/react";
import { renderToStaticMarkup } from "react-dom/server";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, it, vi } from "vitest";
import { copilotContext, copilotUrl } from "@/lib/copilot";
import { CopilotReview, ReviewLink } from "./copilot-review";

afterEach(() => vi.unstubAllEnvs());

it("leaves independent installations and unknown organizations alone", () => {
  for (const config of [
    "",
    "javascript:bad",
    "http://",
    "https://user@core.invalid/copilot",
    "https://c.invalid/copilot?run=1",
  ]) {
    vi.stubEnv("RESANA_COPILOT_URL", config);
    expect(copilotUrl()).toBeNull();
  }
  vi.stubEnv("RESANA_COPILOT_URL", "https://core.invalid/copilot");
  expect(copilotContext("org_other", ["org_active"])).toBeNull();
  expect(copilotContext("org_a&run=1", ["org_a&run=1"])).toBeNull();
  expect(copilotContext(null, [])).toBeNull();
  const { container } = render(<CopilotReview context={null} locale="fa" />);
  expect(container).toBeEmptyDOMElement();
});

it.each(["fa", "en"])("previews ordered, read-only workflows before opening Core (%s)", async (locale) => {
  vi.stubEnv("RESANA_COPILOT_URL", "https://core.invalid/copilot/");
  const context = copilotContext("org_active", ["org_other", { id: "org_active" }]);
  const markup = renderToStaticMarkup(<CopilotReview context={context} locale={locale} />);
  expect(markup).toMatch(/<select[^>]+disabled/u);
  const user = userEvent.setup();
  render(<CopilotReview context={context} locale={locale} />);
  const link = screen.getByRole("link");
  const read = () => new URL(link.getAttribute("href")!);
  expect(read().href).toBe(
    "https://core.invalid/copilot?org=org_active&lang=" + locale + "&playbook=tajrobe_sessions",
  );
  expect(link).toHaveAttribute("rel", "noopener noreferrer");
  const chooser = screen.getByRole("combobox");
  const preview = document.getElementById(chooser.getAttribute("aria-describedby")!);
  expect(chooser).toBeEnabled();
  expect(chooser).toHaveAccessibleName(locale === "fa" ? "انتخاب کار" : "Choose a workflow");
  expect(link).toHaveAccessibleDescription(
    locale === "fa" ? "در زبانهٔ تازه باز می‌شود." : "Opens in a new tab.",
  );
  expect(preview).toHaveAttribute("aria-live", "polite");
  const checkTitle = () => {
    const selected = (chooser as HTMLSelectElement).selectedOptions[0]!;
    expect(chooser.parentElement?.querySelector(".review-selection")).toHaveTextContent(selected.label);
    expect([...read().searchParams.keys()].sort()).toEqual(["lang", "org", "playbook"]);
    expect(read().searchParams.get("org")).toBe("org_active");
    expect(read().searchParams.get("lang")).toBe(locale);
    expect(read().searchParams.get("playbook")).toBe(selected.value);
  };
  checkTitle();
  expect(screen.getAllByRole("listitem")).toHaveLength(1);
  await user.selectOptions(chooser, "career_plan");
  checkTitle();
  expect(read().searchParams.get("playbook")).toBe("career_plan");
  expect(screen.getAllByRole("listitem")).toHaveLength(2);
  await user.selectOptions(chooser, "tajrobe_find_session");
  checkTitle();
  expect(read().searchParams.get("playbook")).toBe("tajrobe_find_session");
  expect(screen.getAllByRole("listitem")).toHaveLength(1);
  await user.selectOptions(chooser, "tajrobe_choose_mentor");
  checkTitle();
  expect(read().searchParams.get("playbook")).toBe("tajrobe_choose_mentor");
  expect([...read().searchParams.keys()]).toEqual(["org", "lang", "playbook"]);
  expect(screen.getAllByRole("listitem")).toHaveLength(3);
  expect(screen.getByText(locale === "fa" ? /جداگانه/ : /separate approval/)).toBeVisible();
  expect(screen.queryByRole("button")).toBeNull();
});

it.each(["fa", "en"])("prepares a contextual task for a verified workspace only (%s)", (locale) => {
  vi.stubEnv("RESANA_COPILOT_URL", "https://core.invalid/copilot");
  const { container, rerender } = render(<ReviewLink context={null} locale={locale} topic="career_plan" />);
  expect(container).toBeEmptyDOMElement();
  const context = copilotContext("org_active", ["org_alternate", { id: "org_active" }]);
  rerender(<ReviewLink context={context} locale={locale} topic="career_plan" />);
  const link = screen.getByRole("link");
  expect(link).toHaveAttribute("target", "_blank");
  expect(link).toHaveAttribute("rel", "noopener noreferrer");
  expect(link).toHaveAttribute(
    "href",
    `https://core.invalid/copilot?org=org_active&lang=${locale}&playbook=career_plan&guidance=actions`,
  );
  expect(link).toHaveAccessibleName(locale === "fa" ? /دستیار رسانا/ : /Resana Copilot/);
});

it.each(["en", "fa"])("does not offer unsupported AI modes on lookup and booking links (%s)", (locale) => {
  vi.stubEnv("RESANA_COPILOT_URL", "https://core.invalid/copilot");
  const context = copilotContext("org_active", [{ id: "org_active" }]);
  const { rerender } = render(<></>);
  for (const topic of ["tajrobe_find_session", "tajrobe_choose_mentor"] as const) {
    rerender(<ReviewLink context={context} locale={locale} topic={topic} />);
    const link = screen.getByRole("link");
    expect(link).toHaveAttribute("href", `https://core.invalid/copilot?org=org_active&lang=${locale}&playbook=${topic}`);
  }
});
