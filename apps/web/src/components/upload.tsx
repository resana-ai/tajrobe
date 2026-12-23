"use client";

import { Button } from "@resana/ui/button";
import { toast } from "@resana/ui/toast";
import { Mic, Paperclip, Square, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect, useRef, useState } from "react";

const LIMIT = 10 * 1024 * 1024;

interface Stored {
  file_id: string;
  file_name: string;
}

async function store(file: File): Promise<Stored | null> {
  const body = new FormData();
  body.set("file", file);
  const response = await fetch("/api/uploads", { method: "POST", body }).catch(() => null);
  return response?.ok ? ((await response.json()) as Stored) : null;
}

/** Up to five files for the mentor: stored at once, and the form carries only their ids. */
export function FilesField({ name, max = 5 }: { name: string; max?: number }) {
  const t = useTranslations("upload");
  const picker = useRef<HTMLInputElement>(null);
  const [files, setFiles] = useState<Stored[]>([]);
  const [busy, setBusy] = useState(false);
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
    <div className="grid gap-2">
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

/** Record a question or an answer. The recording is stored when the person stops, never before. */
export function RecordField({ name }: { name: string }) {
  const t = useTranslations("questions");
  const recorder = useRef<MediaRecorder | null>(null);
  const [state, setState] = useState<"idle" | "recording" | "saving">("idle");
  const [stored, setStored] = useState<Stored | null>(null);
  const [preview, setPreview] = useState<string | null>(null);

  useEffect(() => () => recorder.current?.stream.getTracks().forEach((track) => track.stop()), []);
  useEffect(() => () => void (preview && URL.revokeObjectURL(preview)), [preview]);

  const start = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const media = new MediaRecorder(stream);
      const parts: Blob[] = [];
      media.ondataavailable = (event) => parts.push(event.data);
      media.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop());
        const type = (media.mimeType || "audio/webm").split(";")[0]!;
        const file = new File(parts, `recording.${type.split("/")[1]}`, { type });
        setState("saving");
        const saved = await store(file);
        if (saved) {
          setStored(saved);
          setPreview(URL.createObjectURL(file));
        } else toast({ title: t("recordFailed"), tone: "danger" });
        setState("idle");
      };
      recorder.current = media;
      media.start();
      setState("recording");
    } catch {
      toast({ title: t("recordFailed"), tone: "danger" });
    }
  };

  if (stored && preview) {
    return (
      <div className="flex flex-wrap items-center gap-3">
        <input type="hidden" name={name} value={stored.file_id} />
        <audio controls src={preview} aria-label={t("recorded")} className="h-10 max-w-full" />
        <Button
          variant="ghost"
          size="sm"
          onClick={() => {
            setStored(null);
            setPreview(null);
          }}
        >
          <X aria-hidden /> {t("remove")}
        </Button>
      </div>
    );
  }
  return state === "recording" ? (
    <Button variant="outline" className="justify-self-start" onClick={() => recorder.current?.stop()}>
      <Square aria-hidden /> {t("stop")}
    </Button>
  ) : (
    <Button variant="outline" className="justify-self-start" loading={state === "saving"} onClick={() => void start()}>
      <Mic aria-hidden /> {t("record")}
    </Button>
  );
}
