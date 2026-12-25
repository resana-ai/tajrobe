import { fireEvent, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { renderUI } from "@/test/intl";
import { draftPreparation, saveNotes } from "@/lib/mutations";
import { NotesForm, PrepareForm } from "./session-forms";

vi.mock("@/components/refine", () => ({ Refine: () => null }));
vi.mock("@/lib/mutations", () => ({
  saveNotes: vi.fn(),
  draftNotes: vi.fn(async () => ({ ok: true, data: { mentor_notes: "Summary", action_items: ["Keep this", "New task"] } })),
  joinSession: vi.fn(),
  savePreparation: vi.fn(),
  draftPreparation: vi.fn(),
}));

it("keeps every hand-written question when no slots remain", () => {
  const lines = Array.from({ length: 8 }, (_, i) => `Question ${i + 1}?`);
  const { container } = renderUI(<PrepareForm id="one" questions={lines} />, "en");
  const input = container.querySelector("textarea[name=questions]")!;
  const button = screen.getByRole("button", { name: "Suggest questions with AI" });
  for (const n of [8, 7]) {
    const value = lines.slice(0, n).join("\n");
    fireEvent.change(input, { target: { value } });
    expect(button).toBeDisabled();
    fireEvent.click(button);
    expect(draftPreparation).not.toHaveBeenCalled();
    expect(input).toHaveValue(value);
  }
  fireEvent.change(input, { target: { value: lines.slice(0, 6).join("\n") } });
  expect(button).toBeEnabled();
});

async function prepare() {
  const { container } = renderUI(
    <NotesForm id="one" notes="My notes" steps={[{ title: "Keep this", id: "kept", due_date: "2027-01-08" }]} />,
    "en",
  );
  const field = (name: string) => container.querySelector<HTMLInputElement>(`[name="${name}"]`)!;
  fireEvent.change(field("raw_notes"), { target: { value: "Notes for a mock interview." } });
  fireEvent.click(screen.getByRole("button", { name: "Draft with AI" }));
  await screen.findByText("Summary");
  expect(field("mentor_notes")).toHaveValue("My notes");
  expect(saveNotes).not.toHaveBeenCalled();
  return field;
}

it("appends a reviewed summary to the latest edits while preserving step dates and IDs", async () => {
  const field = await prepare();
  fireEvent.change(field("mentor_notes"), { target: { value: "My new notes" } });
  fireEvent.click(screen.getByText("Add to my notes"));
  expect(field("mentor_notes")).toHaveValue("My new notes\n\nSummary");
  expect(field("step_id")).toHaveValue("kept");
  expect(field("step_due")).toHaveValue("2027-01-08");
  expect(screen.getAllByDisplayValue("Keep this")).toHaveLength(1);
  expect(screen.getByDisplayValue("New task")).toBeInTheDocument();
  expect(saveNotes).not.toHaveBeenCalled();
});

it("does not discard or truncate current work when the merged text would be too long", async () => {
  const field = await prepare();
  const value = "A".repeat(20_000);
  fireEvent.change(field("mentor_notes"), { target: { value } });
  fireEvent.click(screen.getByText("Add to my notes"));
  expect(screen.getByText(/Adding this would exceed/)).toBeInTheDocument();
  fireEvent.click(screen.getByText("Discard suggestion"));
  expect(field("mentor_notes")).toHaveValue(value);
  expect(saveNotes).not.toHaveBeenCalled();
});
