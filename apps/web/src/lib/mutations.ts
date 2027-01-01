"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { getLocale, getTranslations } from "next-intl/server";
import { getPathname } from "@/i18n/navigation";
import type { ActionResult } from "./action-result";
import { flag, int, list, pathId, settle, text } from "./actions";
import { call } from "./api/raw";
import { ORG_COOKIE } from "./constants";
import { env } from "./env";
import { latin } from "./form";
import { getMe } from "./session";

type Method = "POST" | "PUT" | "PATCH" | "DELETE";
const send = async <T,>(method: Method, path: string, body?: unknown) => settle(await call<T>(method, path, { body }));

/** Something that may cost money: charged to the workspace the person saw on the page. */
const buy = async <T,>(path: string, body: unknown) =>
  settle(await call<T>("POST", path, { body, org: (await getMe())?.org_id ?? null }));

async function go(href: string): Promise<never> {
  redirect(getPathname({ href: href as "/", locale: await getLocale() }));
}

const lines = (form: FormData, name: string, split = /\n/) =>
  (text(form, name) ?? "")
    .split(split)
    .map((line) => line.trim())
    .filter(Boolean);

/** Iran has kept one offset all year since 2022. */
const tehran = (date?: string, time?: string) => (date && time ? new Date(`${date}T${time}:00+03:30`).toISOString() : undefined);

// ---- finding and booking

export interface Match {
  mentor: { id: string; display_name: string; headline: string; starting_price_toman: number };
  match_reasons: { code: string; value: string }[];
  explanation?: string | null;
}

export async function suggestMentors(form: FormData): Promise<ActionResult<{ matches: Match[] }>> {
  return send("POST", "/v1/mentors/guided-match", {
    role_or_goal: text(form, "role_or_goal") ?? "",
    skill: text(form, "skill"),
    max_budget_toman: int(form, "max_budget_toman"),
    language: ["fa", "en"].find((value) => value === form.get("language")) ?? null,
  });
}

export async function holdTime(form: FormData): Promise<ActionResult> {
  const result = await send<{ hold_id: string }>("POST", "/v1/holds", {
    offering_id: text(form, "offering_id"),
    start_time_utc: text(form, "start"),
  });
  if (result.ok && result.data) await go(`/booking/${result.data.hold_id}`);
  return result;
}

/** Free: straight to the session. Paid: Core's payment page, which returns to the session. */
export async function book(form: FormData): Promise<ActionResult> {
  const result = await buy<{ booking_id: string; checkout_url?: string | null }>("/v1/bookings", {
    hold_id: pathId(form, "hold_id"),
    pre_session_goal: text(form, "pre_session_goal") ?? "",
    answers: form.getAll("answers").map((value) => String(value).trim()),
    attachment_file_ids: list(form, "file_ids"),
  });
  if (result.ok && result.data) {
    if (result.data.checkout_url) redirect(result.data.checkout_url);
    await go(`/sessions/${result.data.booking_id}`);
  }
  return result;
}

export async function waitForTimes(form: FormData): Promise<ActionResult> {
  return send(flag(form, "wait") ? "PUT" : "DELETE", `/v1/mentors/${pathId(form, "mentor_id")}/waiting`);
}

export async function keepMentor(form: FormData): Promise<ActionResult> {
  return send(flag(form, "keep") ? "PUT" : "DELETE", `/v1/mentors/${pathId(form, "mentor_id")}/favourite`);
}

// ---- one session

const session = (form: FormData, rest: string) => `/v1/bookings/${pathId(form, "id")}${rest}`;

export async function reconcileReceipt(form: FormData): Promise<ActionResult> {
  const result = await send("POST", session(form, "/receipt"));
  if (result.ok) await go(`/sessions/${pathId(form, "id")}`);
  return result;
}

export async function joinSession(form: FormData): Promise<ActionResult<{ meeting_url: string | null }>> {
  return send("POST", session(form, "/join"));
}
export async function savePreparation(form: FormData): Promise<ActionResult> {
  return send("PUT", session(form, "/preparation"), {
    situation: text(form, "situation") ?? "",
    questions: lines(form, "questions"),
  });
}
export async function draftPreparation(form: FormData): Promise<ActionResult<{ questions: string[] }>> {
  return send("POST", session(form, "/preparation/draft"));
}
export async function setMeetingLink(form: FormData): Promise<ActionResult> {
  return send("PUT", session(form, "/meeting-link"), { meeting_url: text(form, "meeting_url") ?? "" });
}
export async function completeSession(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/complete"));
}
export async function reportNoShow(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/no-show"));
}
export async function cancelSession(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/cancel"), { reason: text(form, "reason") ?? "" });
}
export async function moveForConnection(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/connection-problem"), { new_start_utc: text(form, "start") });
}
export async function proposeTimes(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/propose-reschedule"), { start_times_utc: list(form, "start") });
}
export async function acceptTime(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/accept-reschedule"), { selected_slot_index: int(form, "index") });
}
export async function declineTimes(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/decline-reschedule"), { reason: text(form, "reason") ?? "" });
}
export async function draftNotes(form: FormData): Promise<ActionResult<{ mentor_notes: string; action_items: string[] }>> {
  return send("POST", session(form, "/notes/draft"), { raw_notes: text(form, "raw_notes") ?? "" });
}
/** Rows without a title are left out; a row that was there keeps its id. */
function steps(form: FormData) {
  const [ids, days] = [form.getAll("step_id"), form.getAll("step_due")].map((all) => all.map(String));
  return form.getAll("step_title").flatMap((title, i) => {
    const said = String(title).trim();
    return said ? [{ title: said, due_date: days?.[i] || null, ...(ids?.[i] ? { id: ids[i] } : {}) }] : [];
  });
}
export async function saveNotes(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/notes"), {
    mentor_notes: text(form, "mentor_notes") ?? "",
    action_items: steps(form),
  });
}
export async function tickStep(form: FormData): Promise<ActionResult> {
  return send("PATCH", session(form, "/notes/action-items"), { item_id: text(form, "item_id"), completed: flag(form, "completed") });
}
export async function reviewMentor(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/review"), { rating: int(form, "rating"), review_text: text(form, "review_text") ?? "" });
}
export async function openDispute(form: FormData): Promise<ActionResult> {
  return send("POST", session(form, "/dispute"), { reason: text(form, "reason") ?? "", details: text(form, "details") ?? "" });
}

// ---- questions

export async function askQuestion(form: FormData): Promise<ActionResult> {
  const result = await buy<{ id: string; checkout_url?: string | null }>("/v1/questions", {
    offering_id: text(form, "offering_id"),
    question_text: text(form, "question_text") ?? "",
    question_audio_file_id: text(form, "audio"),
  });
  if (result.ok && result.data) {
    if (result.data.checkout_url) redirect(result.data.checkout_url);
    await go(`/questions/${result.data.id}`);
  }
  return result;
}
export async function answerQuestion(form: FormData): Promise<ActionResult> {
  return send("POST", `/v1/questions/${pathId(form, "id")}/answer`, {
    answer_text: text(form, "answer_text"),
    answer_audio_file_id: text(form, "audio"),
  });
}
export async function declineQuestion(form: FormData): Promise<ActionResult> {
  return send("POST", `/v1/questions/${pathId(form, "id")}/decline`, { reason: text(form, "reason") ?? "" });
}

// ---- group sessions

const group = (form: FormData, rest: string) => `/v1/office-hours/${pathId(form, "id")}${rest}`;

/** A free session needs an explicit zero. Both price columns store whole tomans as PostgreSQL integers. */
async function mentorPrice(form: FormData, field: "price_toman" | "price_per_seat_toman"): Promise<number | ActionResult> {
  const raw = text(form, "price")?.replace(/[۰-۹٠-٩]/gu, latin);
  if (raw && /^(?:\d+|\d{1,3}([,٬ \u00a0\u202f])\d{3}(?:\1\d{3})*)$/u.test(raw)) {
    const amount = Number(latin(raw));
    if (amount <= 2_147_483_647) return amount;
  }
  const t = await getTranslations("errors");
  return { ok: false, error: { status: 422, title: t("invalid"), fields: { [field]: t("invalidPrice") } } };
}

export async function planGroup(form: FormData): Promise<ActionResult> {
  const price = await mentorPrice(form, "price_per_seat_toman");
  if (typeof price !== "number") return price;
  const date = text(form, "date");
  const result = await send<{ id: string }>("POST", "/v1/office-hours", {
    topic: text(form, "topic") ?? "",
    description: text(form, "description") ?? "",
    start_time_utc: tehran(date, text(form, "start")),
    end_time_utc: tehran(date, text(form, "end")),
    capacity: int(form, "capacity"),
    price_per_seat_toman: price,
    meeting_url: text(form, "meeting_url"),
  });
  if (result.ok && result.data) await go(`/office-hours/${result.data.id}`);
  return result;
}
export async function takeSeat(form: FormData): Promise<ActionResult> {
  const result = await buy<{ checkout_url?: string | null }>(group(form, "/register"), {
    question_text: text(form, "question_text"),
  });
  if (result.ok && result.data?.checkout_url) redirect(result.data.checkout_url);
  return result;
}
export async function leaveSeat(form: FormData): Promise<ActionResult> {
  return send("DELETE", group(form, "/seat"));
}
export async function cancelGroup(form: FormData): Promise<ActionResult> {
  return send("POST", group(form, "/cancel"));
}
export async function queueQuestion(form: FormData): Promise<ActionResult> {
  return send("POST", group(form, "/questions"), { question_text: text(form, "question_text") ?? "" });
}
export async function tickQueued(form: FormData): Promise<ActionResult> {
  return send("PATCH", group(form, `/questions/${pathId(form, "question_id")}`), { is_answered: flag(form, "is_answered") });
}

// ---- being a mentor

export async function saveProfile(form: FormData): Promise<ActionResult> {
  return send(flag(form, "exists") ? "PUT" : "POST", "/v1/mentors/me", {
    display_name: text(form, "display_name") ?? "",
    headline: text(form, "headline") ?? "",
    bio: text(form, "bio") ?? "",
    years_experience: int(form, "years_experience") ?? 0,
    industry: text(form, "industry") ?? "",
    company_name: text(form, "company_name") ?? null,
    company_display_mode: text(form, "company_display_mode"),
    timezone: text(form, "timezone"),
    skills: lines(form, "skills", /[,،\n]/),
    meeting_url: text(form, "meeting_url") ?? null,
    sheba_payee_id: text(form, "sheba_payee_id") ?? null,
  });
}
export async function sendWorkCode(form: FormData): Promise<ActionResult> {
  return send("POST", "/v1/mentors/me/verify-email", { corporate_email: text(form, "corporate_email") ?? "" });
}
export async function confirmWorkCode(form: FormData): Promise<ActionResult> {
  return send("POST", "/v1/mentors/me/confirm-email", {
    corporate_email: text(form, "corporate_email") ?? "",
    otp: String(int(form, "otp") ?? "").padStart((text(form, "otp") ?? "").length, "0"),
  });
}
export async function setAway(form: FormData): Promise<ActionResult> {
  const until = text(form, "until");
  const away = flag(form, "away");
  return send("PUT", "/v1/mentors/me", { vacation_mode: away, vacation_return_date: away && until ? tehran(until, "00:00") : null });
}
export async function saveOffering(form: FormData): Promise<ActionResult> {
  const id = text(form, "id");
  const price = await mentorPrice(form, "price_toman");
  if (typeof price !== "number") return price;
  const body = {
    title: text(form, "title") ?? "",
    description: text(form, "description") ?? "",
    duration_minutes: int(form, "duration_minutes"),
    price_toman: price,
    is_free: price === 0,
    language: text(form, "language"),
    intake_questions: lines(form, "intake_questions"),
  };
  if (id) return send("PUT", `/v1/offerings/${pathId(form, "id")}`, body);
  return send("POST", "/v1/offerings", { ...body, offering_type: text(form, "offering_type") });
}
export async function removeOffering(form: FormData): Promise<ActionResult> {
  return send("DELETE", `/v1/offerings/${pathId(form, "id")}`);
}
export async function saveHours(form: FormData): Promise<ActionResult> {
  const starts = form.getAll("rule_start").map(String);
  const ends = form.getAll("rule_end").map(String);
  // A single weekly value or one per range. Unreadable values must not become
  // omitted fields, which would silently apply the API's default break or limit.
  const keys = form.getAll("range_key").map(String);
  const errors = new Map<string, "invalidBuffer" | "invalidLimit">();
  const limits = {
    buffer_minutes: form.getAll("buffer_minutes"),
    daily_max_sessions: form.getAll("daily_max_sessions"),
  };
  const own = (name: keyof typeof limits, i: number) => {
    const values = limits[name];
    const raw = String(values[keys.length || values.length > 1 ? i : 0] ?? "").trim();
    const value = Number(latin(raw));
    const buffer = name === "buffer_minutes";
    const valid = buffer ? value >= 0 && value <= 60 : value >= 1 && value <= 12;
    if (!valid || !/^[0-9۰-۹٠-٩]+$/u.test(raw)) {
      errors.set(keys[i] === undefined ? name : `${name}.${keys[i]}`, buffer ? "invalidBuffer" : "invalidLimit");
    }
    return value;
  };
  const rules = form.getAll("rule_day").map((day, i) => ({
    day_of_week: Number(day),
    start_time_local: starts[i],
    end_time_local: ends[i],
    buffer_minutes: own("buffer_minutes", i),
    daily_max_sessions: own("daily_max_sessions", i),
  }));
  if (errors.size) {
    const t = await getTranslations("errors");
    const fields = Object.fromEntries(Array.from(errors, ([name, message]) => [name, t(message)]));
    return { ok: false, error: { status: 422, title: t("invalid"), fields } };
  }
  const reasons = form.getAll("day_off_reason").map((value) => String(value).trim());
  // PUT replaces all overrides, including dates with their own opening times.
  const openingStarts = form.getAll("opening_start").map(String);
  const openingEnds = form.getAll("opening_end").map(String);
  const openingReasons = form.getAll("opening_reason").map(String);
  return send("PUT", "/v1/mentors/me/availability", {
    rules,
    exceptions: [
      ...list(form, "day_off").map((exception_date, i) => ({ exception_date, is_available: false, reason: reasons[i] || null })),
      ...list(form, "opening_date").map((exception_date, i) => ({
        exception_date,
        is_available: true,
        start_time_local: openingStarts[i] || null,
        end_time_local: openingEnds[i] || null,
        reason: openingReasons[i] || null,
      })),
    ],
  });
}

// ---- safety and account

export async function reportMentor(form: FormData): Promise<ActionResult> {
  return send("POST", "/v1/reports", {
    mentor_id: pathId(form, "mentor_id"),
    reason: text(form, "reason") ?? "",
    details: text(form, "details") ?? "",
    block_user: flag(form, "block"),
  });
}
export async function unblockMentor(form: FormData): Promise<ActionResult> {
  return send("DELETE", `/v1/blocks/${pathId(form, "mentor_id")}`);
}
export async function chooseWorkspace(form: FormData): Promise<ActionResult> {
  const org = pathId(form, "org_id");
  const me = await getMe();
  if (!me?.orgs.some((o) => o.id === org)) {
    const t = await getTranslations("errors.codes");
    return { ok: false, error: { status: 403, title: t("not_your_workspace") } };
  }
  (await cookies()).set(ORG_COOKIE, org, {
    httpOnly: true,
    secure: env().APP_URL.startsWith("https://"),
    sameSite: "lax",
    path: "/",
    maxAge: 365 * 86400,
  });
  return { ok: true };
}
export async function deleteMyData(): Promise<ActionResult> {
  return send("DELETE", "/v1/me");
}

// ---- staff

export async function decideDispute(form: FormData): Promise<ActionResult> {
  return send("POST", `/v1/ops/disputes/${pathId(form, "id")}/decide`, {
    refund_percent: int(form, "refund_percent"),
    notes: text(form, "notes") ?? "",
  });
}
export async function decideReport(form: FormData): Promise<ActionResult> {
  return send("POST", `/v1/ops/reports/${pathId(form, "id")}/decide`, {
    notes: text(form, "notes") ?? "",
    suspend_mentor: flag(form, "suspend"),
  });
}
export async function markSent(form: FormData): Promise<ActionResult> {
  return send("POST", `/v1/ops/${pathId(form, "kind")}/${pathId(form, "id")}/sent`, { transfer_ref: text(form, "transfer_ref") ?? "" });
}
