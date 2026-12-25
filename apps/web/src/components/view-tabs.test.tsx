import { render, screen } from "@testing-library/react";
import type { ComponentProps } from "react";
import { expect, it, vi } from "vitest";
import { ViewTabs } from "./view-tabs";

vi.mock("@/i18n/navigation", () => ({ Link: (props: ComponentProps<"a">) => <a {...props} /> }));

it.each(["en", "fa"] as const)("keeps learner and mentor views visible with named links in %s", (lang) => {
  const values = ["mentee", "mentor"];
  const labels = lang === "en"
    ? ["As a learner", "As a mentor"]
    : ["در نقش یادگیرنده", "در نقش راهنما"];
  const items = values.map((value, i) => ({ value, label: labels[i]!, href: `/view?tab=${value}` }));
  render(<ViewTabs label="Views" items={items} current="mentor" />);
  expect(screen.getByRole("navigation").classList.contains("flex-wrap")).toBe(true);
  expect(screen.getAllByRole("link")).toHaveLength(items.length);
  for (const { label, value, href } of items) {
    const link = screen.getByRole("link", { name: label });
    expect(link.getAttribute("href")).toBe(href);
    expect(link.getAttribute("aria-current")).toBe(value === "mentor" ? "page" : null);
    const icon = link.querySelector("svg");
    expect(icon?.getAttribute("aria-hidden")).toBe("true");
    if (value === "mentor") expect(icon?.getAttribute("class")).toContain("presentation");
  }
});
