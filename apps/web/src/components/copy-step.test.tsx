import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, expect, it, vi } from "vitest";
import en from "@/i18n/messages/en.json";
import fa from "@/i18n/messages/fa.json";
import { masirRolesUrl } from "@/lib/masir-url";
import { CopyStep } from "./copy-step";

afterEach(() => {
  cleanup();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

const renderSteps = (locale: "fa" | "en", writeText: (s: string) => Promise<void>) => {
  vi.stubGlobal("navigator", { clipboard: { writeText } });
  render(
    <NextIntlClientProvider locale={locale} timeZone="Asia/Tehran" messages={locale === "en" ? en : fa}>
      <CopyStep title="Review one system design" number={1} />
      <CopyStep title="Prepare one concrete example" number={2} />
    </NextIntlClientProvider>,
  );
};

it("sends no session information when the learner opens the role directory", () => {
  vi.stubEnv("ENVIRONMENT", "production");
  const base = "https://masir.example";
  expect(masirRolesUrl("fa", base + "/")).toBe(base + "/roles");
  expect(masirRolesUrl("en", base)).toBe(base + "/en/roles");
  for (const value of ["", "/goals", "https://id@masir.example/", "http://localhost:3350", "http://masir.example", base + "/goals", base + "#step", base + "?id=1"]) {
    expect(masirRolesUrl("fa", value)).toBeNull();
  }
  vi.stubEnv("ENVIRONMENT", "test");
  expect(masirRolesUrl("en", "http://localhost:3350")).toBe("http://localhost:3350/en/roles");
});

it("copies only the explicitly selected step", async () => {
  const writeText = vi.fn().mockResolvedValue(undefined);
  renderSteps("en", writeText);
  expect(writeText).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole("button", { name: "Copy step 2" }));
  expect(await screen.findByText(en.session.stepCopied)).toBeVisible();
  expect(writeText).toHaveBeenCalledTimes(1);
  expect(writeText).toHaveBeenCalledWith("Prepare one concrete example");
  expect(screen.queryByRole("textbox")).toBeNull();
});

it("keeps the chosen text available when the browser blocks the clipboard", async () => {
  const writeText = vi.fn().mockRejectedValue(new Error("Unavailable"));
  renderSteps("fa", writeText);
  fireEvent.click(screen.getByRole("button", { name: /^کپی قدم [۱1]$/ }));
  const box = await screen.findByRole("textbox", { name: fa.session.copyManually });
  expect(box).toHaveFocus();
  expect(box).toHaveValue("Review one system design");
  expect(screen.queryByText(fa.session.stepCopied)).toBeNull();
});
