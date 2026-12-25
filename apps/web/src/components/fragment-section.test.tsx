import { render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { FragmentSection } from "./fragment-section";

afterEach(() => {
  history.replaceState({}, "", location.pathname);
  vi.useRealTimers();
});

function mount(hash = "#join") {
  vi.useFakeTimers();
  history.replaceState({}, "", location.pathname + hash);
  render(
    <main tabIndex={-1}>
      <input aria-label="Earlier field" />
      <FragmentSection id="join" label="Join" className="scroll-mt-24">Join</FragmentSection>
    </main>,
  );
  const section = screen.getByRole("region", { name: "Join" });
  section.scrollIntoView = vi.fn();
  return section;
}

it("focuses a section that arrived after the document was focused", () => {
  const section = mount();
  screen.getByRole("main").focus();
  vi.advanceTimersByTime(20);
  expect(section).toHaveFocus();
  expect(section.scrollIntoView).toHaveBeenCalledWith({ block: "start", behavior: "instant" });
});

it("does not take focus from an editor", () => {
  const section = mount();
  const field = screen.getByRole("textbox");
  field.focus();
  vi.advanceTimersByTime(20);
  expect(field).toHaveFocus();
  expect(section.scrollIntoView).not.toHaveBeenCalled();
});

it.each(["", "#other", "#join"])("respects a different or changed fragment (%s)", (hash) => {
  const section = mount(hash);
  if (hash === "#join") history.replaceState({}, "", "#other");
  vi.advanceTimersByTime(20);
  expect(section).not.toHaveFocus();
  expect(section.scrollIntoView).not.toHaveBeenCalled();
});
