import { act, fireEvent, screen, waitFor } from "@testing-library/react";
import { Activity, useState } from "react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { MESSAGES, renderUI, translator } from "@/test/intl";
import { ActionForm } from "./action-form";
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

it("waits for a booking file, rejects a malformed receipt and allows a fresh selection", async () => {
  let finish!: (response: Response) => void;
  const upload = vi.fn()
    .mockImplementationOnce(() => new Promise<Response>((resolve) => { finish = resolve; }))
    .mockResolvedValueOnce(Response.json({ file_id: "file_2", file_name: "plan.pdf" }));
  vi.stubGlobal("fetch", upload);
  const book = vi.fn(async (_data: FormData) => ({ ok: true as const }));
  renderUI(
    <ActionForm action={book}>
      <FilesField name="file_ids" />
      <button type="submit">Book</button>
    </ActionForm>,
  );
  await pick(pdf("plan.pdf"));
  await click("Book");
  expect(book).not.toHaveBeenCalled();
  expect(said).toHaveBeenCalledWith({ title: t("wait"), tone: "warning" });
  await act(async () => finish(new Response("incomplete")));
  expect(kept("file_ids")).toEqual([]);
  expect(said).toHaveBeenLastCalledWith({ title: t("failed"), tone: "danger" });
  expect(screen.getByRole("button", { name: t("add") })).toBeEnabled();
  await pick(pdf("plan.pdf"));
  expect(book).not.toHaveBeenCalled();
  await click("Book");
  expect(book.mock.calls[0]?.[0].getAll("file_ids")).toEqual(["file_2"]);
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
  await waitFor(() => expect(said).toHaveBeenCalledWith({ title: q("recordUploadFailed"), tone: "danger" }));
  expect(kept("question_audio")).toEqual([]);
});

it.each(["en", "fa"] as const)("keeps a failed recording for explicit retry and attaches it only on confirmation (%s)", async (locale) => {
  const { questions, errors } = MESSAGES[locale];
  const track = microphone(true);
  const uploads = vi.fn()
    .mockResolvedValueOnce(Response.json({ file_name: "recording.webm" }))
    .mockResolvedValueOnce(Response.json({ file_id: "voice_2", file_name: "recording.webm" }));
  vi.stubGlobal("fetch", uploads);
  const ask = vi.fn(async (_data: FormData) => ({ ok: true as const }));
  renderUI(
    <ActionForm action={ask}>
      <RecordField name="audio" />
      <button type="submit">Submit</button>
    </ActionForm>,
    locale,
  );
  await click(questions.record);
  await click("Submit");
  expect(ask).not.toHaveBeenCalled();
  await click(questions.stop);
  expect(track.stop).toHaveBeenCalledOnce();
  expect(screen.getByRole("alert")).toHaveTextContent(questions.recordUploadFailed);
  expect(screen.getByLabelText(questions.voice)).toHaveAttribute("src", "blob:recording");
  expect(kept("audio")).toEqual([]);
  await click("Submit");
  expect(ask).not.toHaveBeenCalled();
  expect(uploads).toHaveBeenCalledOnce();
  await click(errors.retry);
  expect(screen.queryByRole("alert")).toBeNull();
  expect(kept("audio")).toEqual(["voice_2"]);
  expect(navigator.mediaDevices.getUserMedia).toHaveBeenCalledOnce();
  const files = uploads.mock.calls.map(([, options]) => (options.body as FormData).get("file"));
  expect(files).toHaveLength(2);
  expect(files[0]).toBeInstanceOf(File);
  expect(files[1]).toBe(files[0]);
  expect(ask).not.toHaveBeenCalled();
  await click("Submit");
  expect(ask.mock.calls[0]?.[0].get("audio")).toBe("voice_2");
});

it("ignores an upload that finishes after the recording was removed", async () => {
  microphone(true);
  let finish!: (response: Response) => void;
  vi.stubGlobal("fetch", vi.fn(() => new Promise<Response>((resolve) => { finish = resolve; })));
  renderUI(<RecordField name="audio" />);
  await click(q("record"));
  await click(q("stop"));
  await click(q("remove"));
  await act(async () => finish(Response.json({ file_id: "late", file_name: "recording.webm" })));
  expect(URL.revokeObjectURL).toHaveBeenCalledWith("blob:recording");
  expect(kept("audio")).toEqual([]);
  expect(screen.getByRole("button", { name: q("record") })).toBeEnabled();
});

it("releases the stream if the recorder cannot start", async () => {
  const track = microphone(true);
  vi.stubGlobal("MediaRecorder", class { constructor() { throw new Error("Unavailable"); } });
  renderUI(<RecordField name="audio" />);
  await click(q("record"));
  expect(track.stop).toHaveBeenCalledOnce();
  expect(fetch).not.toHaveBeenCalled();
  expect(screen.getByRole("button", { name: q("record") })).toBeEnabled();
});

function RecordingPage() {
  const [open, setOpen] = useState(true);
  return (
    <>
      <button type="button" onClick={() => setOpen(!open)}>{open ? "Leave" : "Return"}</button>
      <Activity mode={open ? "visible" : "hidden"}>
        <RecordField name="audio" />
      </Activity>
    </>
  );
}

it("allows a fresh recording after leaving a cached page with the microphone on", async () => {
  const track = microphone(true);
  renderUI(<RecordingPage />);
  await click(q("record"));
  await click("Leave");
  expect(track.stop).toHaveBeenCalledOnce();
  await click("Return");
  expect(fetch).not.toHaveBeenCalled();
  await click(q("record"));
  await click(q("stop"));
  expect(kept("audio")).toEqual(["file_1"]);
});

it("keeps a stopped clip for retry after navigating away during an upload", async () => {
  microphone(true);
  let finish!: (response: Response) => void;
  const uploads = vi.fn()
    .mockImplementationOnce(() => new Promise<Response>((resolve) => { finish = resolve; }))
    .mockResolvedValueOnce(Response.json({ file_id: "retry", file_name: "recording.webm" }));
  vi.stubGlobal("fetch", uploads);
  renderUI(<RecordingPage />);
  await click(q("record"));
  await click(q("stop"));
  await click("Leave");
  expect(uploads.mock.calls[0]?.[1].signal.aborted).toBe(true);
  await click("Return");
  await act(async () => finish(Response.json({ file_id: "late", file_name: "recording.webm" })));
  expect(kept("audio")).toEqual([]);
  expect(screen.getByRole("alert")).toHaveTextContent(q("recordUploadFailed"));
  expect(uploads).toHaveBeenCalledOnce();
  await click(MESSAGES.fa.errors.retry);
  expect(kept("audio")).toEqual(["retry"]);
  expect(navigator.mediaDevices.getUserMedia).toHaveBeenCalledOnce();
});
