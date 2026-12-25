import { act, fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { renderUI, translator } from "@/test/intl";
import { FilesField, RecordField } from "./upload";

const said = vi.hoisted(() => vi.fn());
vi.mock("@resana/ui/toast", async (real) => ({ ...(await real<object>()), toast: said }));

const t = translator("upload") as unknown as (key: string, values?: Record<string, string | number>) => string;
const q = translator("questions") as unknown as (key: string, values?: Record<string, string | number>) => string;
const kept = (name: string) => [...document.querySelectorAll<HTMLInputElement>(`input[type=hidden][name=${name}]`)].map((input) => input.value);
const pick = (...files: File[]) => act(async () => void fireEvent.change(document.querySelector("input[type=file]")!, { target: { files } }));
const pdf = (name: string) => new File(["%PDF"], name, { type: "application/pdf" });

let n = 0;
beforeEach(() => {
  n = 0;
  said.mockClear();
  vi.stubGlobal(
    "fetch",
    vi.fn(async (_: string, { body }: { body: FormData }) => {
      n += 1;
      return Response.json({ file_id: `file_${n}`, file_name: (body.get("file") as File).name });
    }),
  );
});
afterEach(() => vi.unstubAllGlobals());

it("stores each file at once and gives the form only its id", async () => {
  renderUI(<FilesField name="file_ids" max={2} />);
  await pick(pdf("one.pdf"), pdf("two.pdf"), pdf("three.pdf"));
  await waitFor(() => expect(kept("file_ids")).toEqual(["file_1", "file_2"]));
  // no more than allowed, and nothing to add then
  expect(document.querySelector("input[type=file]")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: t("remove", { name: "one.pdf" }) }));
  expect(kept("file_ids")).toEqual(["file_2"]);
});

it("says when a file is too large or was not stored, and keeps the others", async () => {
  renderUI(<FilesField name="file_ids" />);
  const large = pdf("large.pdf");
  Object.defineProperty(large, "size", { value: 10 * 1024 * 1024 + 1 });
  await pick(large, pdf("good.pdf"));
  await waitFor(() => expect(kept("file_ids")).toEqual(["file_1"]));
  expect(said).toHaveBeenCalledExactlyOnceWith({ title: t("tooLarge"), tone: "danger" });
  vi.stubGlobal("fetch", vi.fn(async () => new Response(null, { status: 504 })));
  await pick(pdf("lost.pdf"));
  await waitFor(() => expect(said).toHaveBeenLastCalledWith({ title: t("failed"), tone: "danger" }));
  expect(kept("file_ids")).toEqual(["file_1"]);
});

function microphone(allowed: boolean) {
  const track = { stop: vi.fn() };
  const stream = { getTracks: () => [track] };
  vi.stubGlobal("navigator", Object.assign(Object.create(navigator), { mediaDevices: { getUserMedia: vi.fn(async () => (allowed ? stream : Promise.reject(new Error("denied")))) } }));
  vi.stubGlobal(
    "MediaRecorder",
    class {
      stream = stream;
      mimeType = "audio/webm;codecs=opus";
      ondataavailable?: (event: { data: Blob }) => void;
      onstop?: () => Promise<void>;
      start() {}
      stop() {
        this.ondataavailable?.({ data: new Blob(["voice"]) });
        void this.onstop?.();
      }
    },
  );
  URL.createObjectURL = vi.fn(() => "blob:recording");
  URL.revokeObjectURL = vi.fn();
  return track;
}
const click = (name: string) => act(async () => void fireEvent.click(screen.getByRole("button", { name })));

it("stores a recording only when the person stops, and lets go of the microphone", async () => {
  const track = microphone(true);
  renderUI(<RecordField name="question_audio" />);
  await click(q("record"));
  expect(fetch).not.toHaveBeenCalled();
  await click(q("stop"));
  await waitFor(() => expect(kept("question_audio")).toEqual(["file_1"]));
  expect(track.stop).toHaveBeenCalled();
  expect(screen.getByLabelText(q("recorded"))).toBeInTheDocument();
  await click(q("remove"));
  expect(kept("question_audio")).toEqual([]);
});

it("says so when the microphone is not allowed or the recording was not stored", async () => {
  microphone(false);
  const { unmount } = renderUI(<RecordField name="question_audio" />);
  await click(q("record"));
  expect(said).toHaveBeenCalledWith({ title: q("recordFailed"), tone: "danger" });
  unmount();
  said.mockClear();
  microphone(true);
  vi.stubGlobal("fetch", vi.fn(async () => new Response(null, { status: 504 })));
  renderUI(<RecordField name="question_audio" />);
  await click(q("record"));
  await click(q("stop"));
  await waitFor(() => expect(said).toHaveBeenCalledWith({ title: q("recordFailed"), tone: "danger" }));
  expect(kept("question_audio")).toEqual([]);
});
