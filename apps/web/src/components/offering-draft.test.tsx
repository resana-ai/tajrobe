import { act, fireEvent, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import { OfferingForm } from "@/app/[locale]/(app)/mentor/offerings/offering-form";
import { MESSAGES, renderUI } from "@/test/intl";

const save = vi.hoisted(() => vi.fn());
vi.mock("@/lib/mutations", () => ({ saveOffering: save }));
vi.mock("@resana/ui/toast", () => ({ toast: vi.fn() }));

it.each(["en", "fa"] as const)("retains session notes across a switch without including them in a short question in %s", async (locale) => {
  const user = userEvent.setup();
  save.mockClear();
  const t = MESSAGES[locale].offerings;
  const { container } = renderUI(<OfferingForm />, locale);
  const form = container.querySelector("form")!;
  const kind = screen.getByRole("combobox", { name: t.kind });
  const minutes = () => screen.getByRole("combobox", { name: t.minutes });
  const intake = () => screen.getByRole("textbox", { name: t.intake });
  const title = form.querySelector<HTMLInputElement>('[name="title"]')!;
  const question = locale === "en" ? "Which team would you like to join?" : "می‌خواهید به کدام تیم بپیوندید؟";
  await user.type(title, "Design review");
  fireEvent.change(form.querySelector('[name="description"]')!, { target: { value: "Bring a case study." } });
  await user.selectOptions(minutes(), "60");
  await user.type(intake(), question);
  await user.selectOptions(kind, "short_question");
  expect(new FormData(form).has("duration_minutes")).toBe(false);
  expect(new FormData(form).has("intake_questions")).toBe(false);
  expect(screen.queryByRole("textbox", { name: t.intake })).not.toBeInTheDocument();
  await user.selectOptions(kind, "session_1on1");
  expect(minutes()).toHaveValue("60");
  expect(intake()).toHaveValue(question);
  expect(title).toHaveValue("Design review");

  // A rejected attempt leaves both drafts intact. Only the selected fields are submitted.
  await user.selectOptions(kind, "short_question");
  save.mockResolvedValueOnce({ ok: false, error: { title: "Review", fields: { title: "Change title" } } });
  const add = screen.getByRole("button", { name: t.add });
  await act(async () => fireEvent.click(add));
  expect(save).toHaveBeenCalledTimes(1);
  const data = save.mock.lastCall![0] as FormData;
  expect(data.get("offering_type")).toBe("short_question");
  expect(data.has("intake_questions")).toBe(false);
  expect(data.has("duration_minutes")).toBe(false);
  await user.selectOptions(kind, "session_1on1");
  expect(intake()).toHaveValue(question);
  expect(minutes()).toHaveValue("60");
  await user.selectOptions(kind, "short_question");
  save.mockResolvedValueOnce({ ok: true, data: undefined });
  await act(async () => fireEvent.click(add));
  expect(save).toHaveBeenCalledTimes(2);
  expect(title).toHaveValue("");
  expect(kind).toHaveValue("session_1on1");
  const next = new FormData(form);
  expect(next.get("duration_minutes")).toBe("45");
  expect(next.get("intake_questions")).toBe("");
  expect(intake()).toHaveValue("");
  expect(minutes()).toHaveValue("45");
});
