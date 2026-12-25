import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { NextIntlClientProvider } from "next-intl";
import { expect, it, vi } from "vitest";
import { ProductFigure } from "./product-figure";
import { type SceneName, scenes } from "./scenes";

// The router requires a Next request. Browser tests cover the localized URLs.
const route = vi.hoisted(() => ({ current: "/account" }));
vi.mock("@/i18n/navigation", () => ({ Link: "a", usePathname: () => route.current }));

const show = (scene: SceneName, locale = "fa") =>
  render(
    <NextIntlClientProvider locale={locale} messages={{}} timeZone="Asia/Tehran">
      <ProductFigure panel scene={scene} />
    </NextIntlClientProvider>,
  );

it.each(["fa", "en"])("preserves local page state with distinct section links (%s)", (locale) => {
  const other = show("home", locale);
  const destinations = () => screen.getAllByRole("link").map((link) => link.getAttribute("href"));
  expect(destinations()).toEqual(expect.arrayContaining(["/mentors#mentor-search", "/mentors#mentor-results"]));
  other.unmount();
  route.current = "/mentors";
  try {
    show("home", locale);
    expect(destinations()).toEqual(expect.arrayContaining(["#mentor-search", "#mentor-results"]));
  } finally {
    route.current = "/account";
  }
});

it.each(Object.keys(scenes) as SceneName[])("each button of the %s scene belongs to a drawn part", (name) => {
  const { container } = show(name);
  const drawn = new Set([...container.querySelectorAll("[data-part]")].map((g) => g.getAttribute("data-part")));
  const named = scenes[name].parts.map((part) => part.id);
  expect([...drawn].filter(Boolean).sort()).toEqual([...named].sort());
  expect(screen.getAllByRole("button").length).toBeGreaterThan(1);
});

it.each(["fa", "en"])("keeps every destination reachable and highlights the current step (%s)", async (locale) => {
  const user = userEvent.setup();
  show("mentor", locale);
  const [first, second] = screen.getAllByRole("button");
  await user.tab();
  expect(first).toHaveFocus();
  await user.keyboard("{Enter}");
  const links = screen.getAllByRole("link");
  expect(links).toHaveLength(screen.getAllByRole("button").length);
  expect(links[0]).toHaveAttribute("href", "/mentor/offerings");
  expect(links[0]?.closest("li")).toHaveAttribute("data-active");
  first!.style.direction = locale === "fa" ? "rtl" : "ltr";
  await user.keyboard(locale === "fa" ? "{ArrowLeft}" : "{ArrowRight}");
  expect(second).toHaveFocus();
  await user.keyboard("{Shift>}{ArrowRight}{/Shift}");
  expect(second).toHaveFocus();
  await user.hover(second!);
  expect(links[1]).toHaveAttribute("href", "/mentor/availability");
  expect(links[1]?.closest("li")).toHaveAttribute("data-active");
  expect(links[0]?.closest("li")).not.toHaveAttribute("data-active");
  await user.click(second!);
  await user.unhover(second!);
  expect(second).toHaveAttribute("aria-pressed", "true");
  expect(links[1]?.closest("li")).toHaveAttribute("data-active");
});
