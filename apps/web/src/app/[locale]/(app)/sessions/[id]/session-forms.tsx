"use client";

import { Button } from "@resana/ui/button";
import { DatePicker } from "@resana/ui/date-picker";
import { Input } from "@resana/ui/input";
import { Plus, Sparkles, Video, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { useRef, useState } from "react";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AreaField } from "@/components/form-field";
import { Refine } from "@/components/refine";
import { draftNotes, draftPreparation, joinSession, saveNotes, savePreparation } from "@/lib/mutations";

/** Joining records that the person came, then offers the mentor's room (a new tab the person opens). */
export function JoinForm({ id }: { id: string }) {
  const t = useTranslations("session");
  const [room, setRoom] = useState<string | null | undefined>();
  if (room) {
    return (
      <div className="grid gap-2" role="status">
        <p className="text-sm">{t("joined")}</p>
        <Button asChild size="lg">
          <a href={room} target="_blank" rel="noopener noreferrer">
            <Video aria-hidden /> {t("openRoom")}
          </a>
        </Button>
      </div>
    );
  }
  return (
    <ActionForm action={joinSession} success={t("joined")} onSuccess={(result) => setRoom(result.data?.meeting_url ?? null)} className="grid gap-2">
      <input type="hidden" name="id" value={id} />
      <SubmitButton size="lg">{t("join")}</SubmitButton>
      <p className="text-sm text-muted">{room === null ? t("noLink") : t("joinHint")}</p>
    </ActionForm>
  );
}

export interface Step {
  id?: string;
  title: string;
  due_date?: string | null;
}

const MOST_STEPS = 20;

/** Next steps one by one, each with a day if the mentor wants one. The id goes along, so a tick of the mentee stays. */
function StepRows({ steps }: { steps: Step[] }) {
  const t = useTranslations("session");
  const next = useRef(steps.length);
  const [rows, setRows] = useState(() => (steps.length ? steps : [{ title: "" }]).map((step, key) => ({ key, step })));
  return (
    <fieldset className="grid gap-3">
      <legend className="mb-1 text-sm font-medium">{t("steps")}</legend>
      <p className="text-sm text-muted">{t("stepsHint")}</p>
      {rows.map(({ key, step }, i) => (
        <div key={key} className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2 sm:grid-cols-[minmax(0,1fr)_13rem_auto]">
          <input type="hidden" name="step_id" value={step.id ?? ""} />
          <Input name="step_title" defaultValue={step.title} maxLength={200} dir="auto" aria-label={t("stepTitle", { n: i + 1 })} />
          <Button variant="ghost" size="icon" className="sm:order-last" aria-label={t("stepRemove", { n: i + 1 })} onClick={() => setRows((all) => all.filter((row) => row.key !== key))}>
            <X aria-hidden />
          </Button>
          <StepDay due={step.due_date ?? ""} />
        </div>
      ))}
      <Button
        variant="outline"
        size="sm"
        className="justify-self-start"
        disabled={rows.length >= MOST_STEPS}
        onClick={() => {
          next.current += 1;
          const key = next.current;
          setRows((all) => [...all, { key, step: { title: "" } }]);
        }}
      >
        <Plus aria-hidden /> {t("stepAdd")}
      </Button>
    </fieldset>
  );
}

function StepDay({ due }: { due: string }) {
  const t = useTranslations("session");
  const [day, setDay] = useState<string | null>(due || null);
  return (
    <div className="col-span-2 sm:col-span-1">
      <input type="hidden" name="step_due" value={day ?? ""} />
      <DatePicker value={day} onChange={setDay} placeholder={t("stepDay")} />
    </div>
  );
}

/** The mentor writes the notes, or lets the assistant draft them; only saving shares anything. */
export function NotesForm({ id, notes = "", steps = [] }: { id: string; notes?: string; steps?: Step[] }) {
  const t = useTranslations("session");
  const common = useTranslations("common");
  const [draft, setDraft] = useState({ version: 0, notes, steps });
  const [preview, setPreview] = useState<{ mentor_notes: string; action_items: string[] }>();
  const [tooLong, setTooLong] = useState(false);
  const editor = useRef<HTMLDivElement>(null);
  function append() {
    const form = editor.current?.querySelector("form");
    if (!form || !preview) return;
    // Include edits made while the request was pending. Keep each step's identity and due date.
    const current = new FormData(form);
    const ids = current.getAll("step_id");
    const days = current.getAll("step_due");
    const merged: Step[] = current.getAll("step_title").map((title, i) => ({
      title: String(title),
      id: String(ids[i] || "") || undefined,
      due_date: String(days[i] || "") || null,
    })).filter((row) => row.title.trim() || row.id || row.due_date);
    for (const title of preview.action_items) {
      if (!merged.some((s) => s.title.trim() === title)) merged.push({ title });
    }
    const combined = [String(current.get("mentor_notes") || ""), preview.mentor_notes].filter(Boolean).join("\n\n");
    if (combined.length > 20000 || merged.length > MOST_STEPS) {
      setTooLong(true);
      return;
    }
    setDraft((old) => ({ version: old.version + 1, notes: combined, steps: merged }));
    setPreview(undefined);
  }
  return (
    <div className="grid gap-5">
      <ActionForm
        action={draftNotes}
        onSuccess={({ data }) => { setPreview(data); setTooLong(false); }}
        className="grid gap-3 rounded-control bg-sunken p-4"
      >
        <input type="hidden" name="id" value={id} />
        <AreaField name="raw_notes" label={t("rough")} hint={t("draftHint")} rows={3} required minLength={20} maxLength={20000} />
        <SubmitButton variant="outline" className="justify-self-start">
          <Sparkles aria-hidden /> {t("draft")}
        </SubmitButton>
      </ActionForm>
      {preview ? (
        <section data-note-preview aria-live="polite" className="grid min-w-0 gap-3 border-y border-line py-4 [overflow-wrap:anywhere]">
          <h3 className="text-sm font-semibold">{t("preview")}</h3>
          <p dir="auto" className="whitespace-pre-wrap leading-7">{preview.mentor_notes}</p>
          {preview.action_items.length ? (
            <ul className="list-inside list-disc text-sm leading-7">
              {preview.action_items.map((item, index) => <li key={index} dir="auto">{item}</li>)}
            </ul>
          ) : null}
          {tooLong ? <p role="alert">{t("tooLong")}</p> : null}
          <div className="flex flex-wrap gap-2">
            <Button type="button" variant="outline" onClick={append}>{t("append")}</Button>
            <Button type="button" variant="ghost" onClick={() => setPreview(undefined)}>{t("dismiss")}</Button>
          </div>
        </section>
      ) : null}
      <div ref={editor}>
        <ActionForm action={saveNotes} success={common("saved")} className="grid gap-4">
          <input type="hidden" name="id" value={id} />
          <AreaField key={`n${draft.version}`} name="mentor_notes" label={t("writeNotes")} defaultValue={draft.notes} rows={7} required minLength={5} maxLength={20000} />
          <StepRows key={`s${draft.version}`} steps={draft.steps} />
          <SubmitButton className="justify-self-start">{common("save")}</SubmitButton>
        </ActionForm>
      </div>
    </div>
  );
}

const MOST = 7;

/** What the mentee wants the mentor to read first. Suggested questions are added to the list, never saved for them. */
export function PrepareForm({ id, situation = "", questions = [] }: { id: string; situation?: string; questions?: string[] }) {
  const t = useTranslations("session");
  const common = useTranslations("common");
  const [text, setText] = useState(questions.join("\n"));
  const count = text.split("\n").filter((line) => line.trim()).length;
  const add = (found: string[]) =>
    setText((old) => {
      const own = old.split("\n").filter((line) => line.trim());
      const remaining = MOST - own.length;
      if (remaining <= 0) return old;
      const next = found.filter((question) => !own.includes(question)).slice(0, remaining);
      return next.length ? [old, ...next].filter(Boolean).join("\n") : old;
    });
  return (
    <div className="grid gap-4">
      <ActionForm action={savePreparation} success={common("saved")} className="grid gap-4">
        <input type="hidden" name="id" value={id} />
        <AreaField name="situation" label={t("situation")} hint={t("situationHint")} defaultValue={situation} rows={4} maxLength={3000} />
        <Refine target="situation" surface="preparation" field="What a mentee tells a mentor before a session" />
        <AreaField name="questions" label={t("myQuestions")} hint={t("myQuestionsHint")} value={text} onChange={(event) => setText(event.target.value)} rows={5} />
        <SubmitButton className="justify-self-start">{common("save")}</SubmitButton>
      </ActionForm>
      <ActionForm action={draftPreparation} onSuccess={({ data }) => data && add(data.questions)} className="grid gap-2">
        <input type="hidden" name="id" value={id} />
        <SubmitButton disabled={count >= MOST} variant="outline" className="justify-self-start">
          {t("suggestQuestions")}
        </SubmitButton>
        <p role="status" className="text-sm text-muted">{t(count >= MOST ? "questionsFull" : "suggestQuestionsHint")}</p>
      </ActionForm>
    </div>
  );
}
