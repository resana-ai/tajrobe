import { act, fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createTranslator } from "next-intl";
import { beforeEach, expect, it, vi } from "vitest";
import en from "@/i18n/messages/en.json";
import { findHistory } from "@/lib/find-history";
import { HistoryFinder } from "./history-finder";

const call = vi.hoisted(() => vi.fn());
vi.mock("@/i18n/navigation", () => ({ Link: "a" }));
vi.mock("@/lib/api/raw", () => ({ call }));
vi.mock("next-intl/server", () => ({
  getLocale: async () => "en",
  getTranslations: async () => createTranslator({ locale: "en", messages: en, namespace: "status" }),
}));

beforeEach(() => {
  call.mockReset();
});

const meeting = {
  id: "booking-a",
  title: "From prototypes to production",
  contact: "Noor",
  at: "2026-11-14T10:00:00Z",
  status: "awaiting_payment",
};
const response = (items: unknown[], total = items.length) => ({ data: { items, total }, response: new Response() });

it("validates history requests before asking the product for personal records", async () => {
  for (const text of ["...", "!", "  ", "a".repeat(161)]) {
    expect(await findHistory("questions", "mentee", text, 0)).toEqual({ error: "invalid" });
  }
  for (const offset of [0.5, -1, 100001]) {
    expect(await findHistory("bookings", "mentor", "test", offset)).toEqual({ error: "invalid" });
  }
  expect(call).not.toHaveBeenCalled();
});

it.each([[401, "expired"], [403, "denied"], [422, "invalid"], [503, "unavailable"]] as const)(
  "presents the right recovery for status %d", async (status, error) => {
    call.mockResolvedValue({ response: new Response(null, { status }) });
    expect(await findHistory("bookings", "mentor", "Noor", 0)).toEqual({ error });
  },
);

it("moves between history pages and clears the displayed records with keyboard focus intact", async () => {
  const user = userEvent.setup();
  call.mockResolvedValueOnce(response([meeting], 11))
    .mockResolvedValueOnce(response([{ ...meeting, id: "booking-b", title: "Product design", contact: null, status: "new_state" }], 11))
    .mockResolvedValueOnce(response([meeting], 11));
  render(<HistoryFinder kind="bookings" role="mentor" fa={false} />);
  await user.click(screen.getByText("Search all sessions"));
  const input = screen.getByRole("searchbox");
  await user.type(input, "  Design  {Enter}");
  expect(await screen.findByText(meeting.title)).toBeVisible();
  expect(screen.getByRole("link")).toHaveAttribute("href", "/sessions/booking-a");
  expect(screen.getByRole("link")).toHaveTextContent(en.status.awaiting_payment);
  expect(call).toHaveBeenCalledWith("POST", "/v1/bookings/search", {
    personal: true, body: { query: "Design", role: "mentor", offset: 0, limit: 10 },
  });
  expect(screen.getByRole("button", { name: "Previous" })).toBeDisabled();
  await user.click(screen.getByRole("button", { name: "Next" }));
  expect(await screen.findByText("Product design")).toBeVisible();
  expect(screen.getByRole("link")).toHaveTextContent("new_state");
  expect(screen.getByRole("status")).toHaveTextContent("11–11 of 11");
  expect(screen.getByRole("button", { name: "Next" })).toBeDisabled();
  await user.click(screen.getByRole("button", { name: "Previous" }));
  expect(await screen.findByText(meeting.title)).toBeVisible();
  await user.click(screen.getByRole("button", { name: "Clear" }));
  expect(input).toHaveFocus();
  expect(input).toHaveValue("");
  expect(screen.queryByRole("link")).toBeNull();
});

it("keeps stale matches out when the search text changes and recovers after a network failure", async () => {
  const user = userEvent.setup();
  const late = Promise.withResolvers<ReturnType<typeof response>>();
  call.mockReturnValueOnce(late.promise).mockRejectedValueOnce(new Error("offline"))
    .mockResolvedValueOnce(response([])).mockResolvedValueOnce(response([meeting]));
  const { container } = render(<HistoryFinder kind="questions" role="mentee" fa />);
  fireEvent.click(container.querySelector("summary")!);
  const input = screen.getByRole("searchbox");
  await user.type(input, "مصاحبه{Enter}");
  expect(screen.getByRole("status")).toHaveTextContent("در حال جست‌وجو");
  await user.type(input, " کاری");
  await act(async () => late.resolve(response([meeting])));
  expect(screen.queryByRole("link")).toBeNull();
  await user.type(input, "{Enter}");
  expect(screen.getByRole("status")).toHaveTextContent("دسترسی به سوابق ممکن نشد");
  await user.type(input, "{Enter}");
  expect(screen.getByRole("status")).toHaveTextContent("نتیجه‌ای نبود");
  await user.type(input, "{Enter}");
  expect(await screen.findByRole("link")).toHaveAttribute("href", "/questions/booking-a");
  expect(call).toHaveBeenLastCalledWith("POST", "/v1/questions/search", {
    personal: true, body: { query: "مصاحبه کاری", role: "mentee", offset: 0, limit: 10 },
  });
});
