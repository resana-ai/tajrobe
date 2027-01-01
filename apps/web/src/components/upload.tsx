"use client";

import { Button } from "@resana/ui/button";
import { toast } from "@resana/ui/toast";
import { Mic, Paperclip, RotateCcw, Square, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect, useLayoutEffect, useRef, useState } from "react";

const LIMIT = 10 * 1024 * 1024;

interface Stored {
  file_id: string;
  file_name: string;
}

async function store(file: File, signal?: AbortSignal): Promise<Stored | null> {
  const body = new FormData();
  body.set("file", file);
  try {
    const response = await fetch("/api/uploads", { method: "POST", body, signal });
    if (!response.ok) return null;
    const data: unknown = await response.json();
    if (!data || typeof data !== "object" || !("file_id" in data) || !("file_name" in data)) return null;
    const { file_id, file_name } = data;
    if (typeof file_id !== "string" || !file_id.trim() || typeof file_name !== "string" || !file_name.trim()) return null;
    return { file_id, file_name };
  } catch {
    return null;
  }
}

// The form submits only stored IDs. Block a click or Enter while the person's
// attachment is still missing, without automatically submitting it later.
function useAttachmentGuard(message: string | null) {
  const container = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const form = container.current?.closest("form");
    if (!message || !form) return;
    const explain = (event: SubmitEvent) => {
      event.preventDefault();
      toast({ title: message, tone: "warning" });
    };
    form.addEventListener("submit", explain);
    return () => form.removeEventListener("submit", explain);
  }, [message]);
  return container;
}

/** Up to five files for the mentor: stored at once, and the form carries only their ids. */
export function FilesField({ name, max = 5 }: { name: string; max?: number }) {
  const t = useTranslations("upload");
  const picker = useRef<HTMLInputElement>(null);
  const [files, setFiles] = useState<Stored[]>([]);
  const [busy, setBusy] = useState(false);
  const container = useAttachmentGuard(busy ? t("wait") : null);
  const pick = async (picked: File[]) => {
    setBusy(true);
    for (const file of picked.slice(0, max - files.length)) {
      if (file.size > LIMIT) {
        toast({ title: t("tooLarge"), tone: "danger" });
        continue;
      }
      const stored = await store(file);
      if (stored) setFiles((all) => [...all, stored]);
      else toast({ title: t("failed"), tone: "danger" });
    }
    setBusy(false);
  };
  return (
    <div ref={container} aria-busy={busy} className="grid gap-2">
      {files.length ? (
        <ul className="grid gap-2">
          {files.map((file) => (
            <li key={file.file_id} className="flex items-center gap-2 rounded-control border border-line px-3 py-1 text-sm">
              <Paperclip aria-hidden className="size-4 text-muted" />
              <span dir="auto" className="min-w-0 flex-1 truncate">
                {file.file_name}
              </span>
              <input type="hidden" name={name} value={file.file_id} />
              <Button
                variant="ghost"
                size="icon"
                aria-label={t("remove", { name: file.file_name })}
                onClick={() => setFiles((all) => all.filter((f) => f.file_id !== file.file_id))}
              >
                <X aria-hidden />
              </Button>
            </li>
          ))}
        </ul>
      ) : null}
      {files.length < max ? (
        <>
          <input
            ref={picker}
            type="file"
            multiple
            hidden
            accept="application/pdf,image/jpeg,image/png,.doc,.docx"
            onChange={(event) => {
              void pick([...(event.target.files ?? [])]);
              event.target.value = "";
            }}
          />
          <Button variant="outline" className="justify-self-start" loading={busy} onClick={() => picker.current?.click()}>
            <Paperclip aria-hidden /> {t("add")}
          </Button>
        </>
      ) : null}
    </div>
  );
}

type Voice =
  | { state: "idle" | "requesting" | "recording" }
  | { state: "saving" | "failed"; file: File }
  | { state: "attached"; file: File; id: string };

/** Keep the original clip for review and explicit retry until the person removes it or leaves. */
export function RecordField({ name }: { name: string }) {
  const t = useTranslations("questions");
  const upload = useTranslations("upload");
  const errors = useTranslations("errors");
  const recorder = useRef<MediaRecorder | null>(null);
  const operation = useRef<AbortController | null>(null);
  const audio = useRef<HTMLAudioElement>(null);
  const [voice, setVoice] = useState<Voice>({ state: "idle" });
  const file = "file" in voice ? voice.file : null;
  const problem = file && file.size > LIMIT ? upload("tooLarge") : t("recordUploadFailed");
  const blocker = voice.state === "failed" ? problem
    : voice.state === "recording" || voice.state === "requesting" ? t("finishRecording")
    : voice.state === "saving" ? upload("wait") : null;
  const container = useAttachmentGuard(blocker);

  useEffect(() => () => {
    operation.current?.abort();
    operation.current = null;
    const media = recorder.current;
    recorder.current = null;
    if (media) {
      media.onstop = null;
      media.stream.getTracks().forEach((track) => track.stop());
    }
    // Next can hide the form and keep its state. Do not leave the returning
    // user waiting on a cancelled request or a microphone that was released.
    setVoice((previous) => {
      if (previous.state === "saving") return { state: "failed", file: previous.file };
      if (previous.state === "requesting" || previous.state === "recording") return { state: "idle" };
      return previous;
    });
  }, []);
  useEffect(() => {
    if (!file || !audio.current) return;
    const url = URL.createObjectURL(file);
    audio.current.src = url;
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const attach = async (clip: File) => {
    const request = new AbortController();
    operation.current = request;
    setVoice({ state: "saving", file: clip });
    const saved = clip.size > LIMIT ? null : await store(clip, request.signal);
    if (request.signal.aborted) return;
    if (saved) setVoice({ state: "attached", file: clip, id: saved.file_id });
    else {
      setVoice({ state: "failed", file: clip });
      toast({ title: clip.size > LIMIT ? upload("tooLarge") : t("recordUploadFailed"), tone: "danger" });
    }
  };

  const start = async () => {
    const request = new AbortController();
    operation.current = request;
    setVoice({ state: "requesting" });
    let stream: MediaStream | undefined;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (request.signal.aborted) {
        stream.getTracks().forEach((track) => track.stop());
        return;
      }
      const media = new MediaRecorder(stream);
      const parts: Blob[] = [];
      media.ondataavailable = (event) => parts.push(event.data);
      media.onstop = () => {
        recorder.current = null;
        media.stream.getTracks().forEach((track) => track.stop());
        if (request.signal.aborted) return;
        const type = (media.mimeType || "audio/webm").split(";")[0]!;
        const clip = new File(parts, `recording.${type.split("/")[1]}`, { type });
        if (clip.size) void attach(clip);
        else {
          setVoice({ state: "idle" });
          toast({ title: t("recordFailed"), tone: "danger" });
        }
      };
      recorder.current = media;
      media.start();
      setVoice({ state: "recording" });
    } catch {
      recorder.current = null;
      stream?.getTracks().forEach((track) => track.stop());
      if (request.signal.aborted) return;
      setVoice({ state: "idle" });
      toast({ title: t("recordFailed"), tone: "danger" });
    }
  };

  return (
    <div ref={container} className="flex flex-wrap items-center gap-3">
      {file ? (
        <>
          {voice.state === "attached" ? <input type="hidden" name={name} value={voice.id} /> : null}
          <audio ref={audio} controls aria-label={voice.state === "attached" ? t("recorded") : t("voice")} className="h-10 max-w-full" />
          {voice.state === "saving" ? <p role="status">{upload("wait")}</p> : null}
          {voice.state === "failed" ? (
            <>
              <p role="alert">{problem}</p>
              {file.size <= LIMIT ? (
                <Button variant="outline" size="sm" onClick={() => void attach(file)}>
                  <RotateCcw aria-hidden /> {errors("retry")}
                </Button>
              ) : null}
            </>
          ) : null}
          <Button variant="ghost" size="sm" onClick={() => {
            operation.current?.abort();
            setVoice({ state: "idle" });
          }}>
            <X aria-hidden /> {t("remove")}
          </Button>
        </>
      ) : voice.state === "recording" ? (
        <Button variant="outline" onClick={() => recorder.current?.stop()}>
          <Square aria-hidden /> {t("stop")}
        </Button>
      ) : (
        <Button variant="outline" loading={voice.state === "requesting"} onClick={() => void start()}>
          <Mic aria-hidden /> {t("record")}
        </Button>
      )}
    </div>
  );
}
