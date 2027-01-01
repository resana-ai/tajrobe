import { readdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { differences } from "@/test/contract";
import { translator } from "@/test/intl";
import * as actions from "./mutations";

/**
 * Every form action with the real reading of forms, the real call and the real error texts. Only Next's own request
 * functions and the network are replaced. What is sent is compared with the API's description too.
 */
const next = vi.hoisted(() => ({ locale: "fa" as "fa" | "en", refresh: vi.fn(), set: vi.fn(), me: { org_id: "org_1", orgs: [{ id: "org_1" }, { id: "org_2" }] } }));
class Left extends Error {}

vi.mock("next/cache", () => ({ refresh: next.refresh }));
vi.mock("next/headers", () => ({
  cookies: async () => ({ get: (name: string) => ({ value: name.includes("org") ? "org_old" : "person-token" }), set: next.set }),
}));
vi.mock("next/navigation", () => ({
  redirect: (to: string) => {
    throw new Left(to);
  },
}));
vi.mock("next-intl/server", () => ({ getLocale: async () => next.locale, getTranslations: async (name: string) => translator(name, next.locale) }));
vi.mock("@/i18n/navigation", () => ({ getPathname: ({ href, locale }: { href: string; locale: string }) => (locale === "fa" ? href : `/${locale}${href}`) }));
vi.mock("./session", () => ({ getMe: async () => next.me }));

const ID = "0b5cf3a2-7d1e-4c58-9a3b-1f2e3d4c5b6a";
const OTHER = "7f1d2c3b-4a59-4687-8d9e-0a1b2c3d4e5f";
const START = "2027-01-10T15:30:00+00:00";

type Fields = Record<string, string | string[]>;
function form(fields: Fields): FormData {
  const data = new FormData();
  for (const [name, value] of Object.entries(fields)) for (const one of [value].flat()) data.append(name, one);
  return data;
}

let request: { method: string; path: string; body: unknown; headers: Record<string, string> } | undefined;
function answer(status: number, body?: unknown) {
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: URL, init: RequestInit) => {
      request = {
        method: init.method ?? "",
        path: url.pathname,
        body: init.body === undefined ? undefined : JSON.parse(String(init.body)),
        headers: init.headers as Record<string, string>,
      };
      return new Response(status === 204 ? null : typeof body === "string" ? body : JSON.stringify(body ?? {}), { status });
    }),
  );
}
const problem = (status: number, code: string, invalid_params?: { name: string }[]) =>
  answer(status, { type: "https://tajrobe.resana.ai/problems/x", title: "internal words", status, code, invalid_params });

beforeEach(() => {
  request = undefined;
  next.locale = "fa";
  next.refresh.mockClear();
  next.set.mockClear();
});

type Name = Exclude<keyof typeof actions, "chooseWorkspace">;
type Case = [name: Name, fields: Fields, method: string, path: string, body?: unknown];
const session = (rest: string) => `/v1/bookings/${ID}${rest}`;

const CASES: Case[] = [
  // what costs money
  ["reconcileReceipt", { id: ID }, "POST", session("/receipt")],
  ["book", { hold_id: ID, pre_session_goal: " می‌خواهم مدیر محصول شوم ", answers: ["یک", " دو "], file_ids: ["file_1"] }, "POST", "/v1/bookings",
    { hold_id: ID, pre_session_goal: "می‌خواهم مدیر محصول شوم", answers: ["یک", "دو"], attachment_file_ids: ["file_1"] }],
  ["askQuestion", { offering_id: ID, question_text: "چه نمونه‌کاری بسازم؟" }, "POST", "/v1/questions", { offering_id: ID, question_text: "چه نمونه‌کاری بسازم؟" }],
  ["takeSeat", { id: ID, question_text: "رزومه یا نمونه‌کار؟" }, "POST", `/v1/office-hours/${ID}/register`, { question_text: "رزومه یا نمونه‌کار؟" }],
  ["decideDispute", { id: ID, refund_percent: "۵۰", notes: "هر دو دیر آمدند" }, "POST", `/v1/ops/disputes/${ID}/decide`, { refund_percent: 50, notes: "هر دو دیر آمدند" }],
  ["markSent", { kind: "payouts", id: ID, transfer_ref: "PAY-1405-77" }, "POST", `/v1/ops/payouts/${ID}/sent`, { transfer_ref: "PAY-1405-77" }],
  // what reaches another person
  ["cancelSession", { id: ID, reason: "برنامه‌ام تغییر کرد" }, "POST", session("/cancel"), { reason: "برنامه‌ام تغییر کرد" }],
  ["moveForConnection", { id: ID, start: START }, "POST", session("/connection-problem"), { new_start_utc: START }],
  ["proposeTimes", { id: ID, start: [START, "2027-01-11T15:30:00+00:00"] }, "POST", session("/propose-reschedule"), { start_times_utc: [START, "2027-01-11T15:30:00+00:00"] }],
  ["acceptTime", { id: ID, index: "1" }, "POST", session("/accept-reschedule"), { selected_slot_index: 1 }],
  ["declineTimes", { id: ID, reason: "این زمان‌ها سر کارم" }, "POST", session("/decline-reschedule"), { reason: "این زمان‌ها سر کارم" }],
  ["completeSession", { id: ID }, "POST", session("/complete")],
  ["reportNoShow", { id: ID }, "POST", session("/no-show")],
  ["openDispute", { id: ID, reason: "کیفیت جلسه", details: "جلسه نیمه‌کاره ماند و ادامه پیدا نکرد." }, "POST", session("/dispute"),
    { reason: "کیفیت جلسه", details: "جلسه نیمه‌کاره ماند و ادامه پیدا نکرد." }],
  ["reviewMentor", { id: ID, rating: "۴", review_text: "پیشنهادهای روشنی داد و وقت را خوب نگه داشت." }, "POST", session("/review"),
    { rating: 4, review_text: "پیشنهادهای روشنی داد و وقت را خوب نگه داشت." }],
  ["setMeetingLink", { id: ID, meeting_url: "https://meet.jit.si/room" }, "PUT", session("/meeting-link"), { meeting_url: "https://meet.jit.si/room" }],
  ["answerQuestion", { id: ID, answer_text: "از یک مسئلهٔ واقعی شروع کنید." }, "POST", `/v1/questions/${ID}/answer`, { answer_text: "از یک مسئلهٔ واقعی شروع کنید." }],
  ["declineQuestion", { id: ID, reason: "در این زمینه تجربه ندارم" }, "POST", `/v1/questions/${ID}/decline`, { reason: "در این زمینه تجربه ندارم" }],
  ["cancelGroup", { id: ID }, "POST", `/v1/office-hours/${ID}/cancel`],
  ["queueQuestion", { id: ID, question_text: "از کجا شروع کنم؟" }, "POST", `/v1/office-hours/${ID}/questions`, { question_text: "از کجا شروع کنم؟" }],
  ["tickQueued", { id: ID, question_id: OTHER, is_answered: "true" }, "PATCH", `/v1/office-hours/${ID}/questions/${OTHER}`, { is_answered: true }],
  ["reportMentor", { mentor_id: ID, reason: "رفتار نامناسب", details: "در گفت‌وگو توهین کرد و ادامه داد.", block: "on" }, "POST", "/v1/reports",
    { mentor_id: ID, reason: "رفتار نامناسب", details: "در گفت‌وگو توهین کرد و ادامه داد.", block_user: true }],
  ["decideReport", { id: ID, notes: "گفت‌وگو بررسی شد", suspend: "on" }, "POST", `/v1/ops/reports/${ID}/decide`, { notes: "گفت‌وگو بررسی شد", suspend_mentor: true }],
  ["sendWorkCode", { corporate_email: "negar@company.example" }, "POST", "/v1/mentors/me/verify-email", { corporate_email: "negar@company.example" }],
  // a code keeps its zeros
  ["confirmWorkCode", { corporate_email: "negar@company.example", otp: "۰۰۴۲۱۷" }, "POST", "/v1/mentors/me/confirm-email", { corporate_email: "negar@company.example", otp: "004217" }],
  // what deletes
  ["deleteMyData", {}, "DELETE", "/v1/me"],
  ["removeOffering", { id: ID }, "DELETE", `/v1/offerings/${ID}`],
  ["leaveSeat", { id: ID }, "DELETE", `/v1/office-hours/${ID}/seat`],
  ["unblockMentor", { mentor_id: ID }, "DELETE", `/v1/blocks/${ID}`],
  // what saves
  ["holdTime", { offering_id: ID, start: START }, "POST", "/v1/holds", { offering_id: ID, start_time_utc: START }],
  ["savePreparation", { id: ID, situation: "سه سال پشتیبانی", questions: "نمونه‌کار؟\n\n مصاحبه؟ " }, "PUT", session("/preparation"),
    { situation: "سه سال پشتیبانی", questions: ["نمونه‌کار؟", "مصاحبه؟"] }],
  // an empty row goes away, a row that was there keeps its id, a day may be missing
  ["saveNotes", { id: ID, mentor_notes: "نتیجه را با عدد بنویسید", step_id: [OTHER, "", ""], step_title: ["نوشتن نتیجه", " ", "فرستادن نسخهٔ تازه"], step_due: ["2027-01-20", "", ""] }, "POST", session("/notes"),
    { mentor_notes: "نتیجه را با عدد بنویسید", action_items: [{ title: "نوشتن نتیجه", due_date: "2027-01-20", id: OTHER }, { title: "فرستادن نسخهٔ تازه", due_date: null }] }],
  ["tickStep", { id: ID, item_id: OTHER, completed: "true" }, "PATCH", session("/notes/action-items"), { item_id: OTHER, completed: true }],
  ["planGroup", { topic: "ورود به مدیریت محصول", description: "یک ساعت گفت‌وگوی گروهی", date: "2027-01-10", start: "21:00", end: "22:00", capacity: "۱۲", price: "۱۵۰٬۰۰۰" }, "POST", "/v1/office-hours",
    { topic: "ورود به مدیریت محصول", description: "یک ساعت گفت‌وگوی گروهی", start_time_utc: "2027-01-10T17:30:00.000Z", end_time_utc: "2027-01-10T18:30:00.000Z", capacity: 12, price_per_seat_toman: 150_000 }],
  ["saveProfile", { exists: "true", display_name: "نگار حسینی", headline: "مدیر محصول", bio: "ده سال تجربه در فین‌تک", years_experience: "۱۰", industry: "فناوری مالی", company_display_mode: "anonymous", timezone: "Asia/Tehran", skills: "مصاحبه، محصول, داده" }, "PUT", "/v1/mentors/me",
    { display_name: "نگار حسینی", headline: "مدیر محصول", bio: "ده سال تجربه در فین‌تک", years_experience: 10, industry: "فناوری مالی", company_name: null, company_display_mode: "anonymous", timezone: "Asia/Tehran", skills: ["مصاحبه", "محصول", "داده"], meeting_url: null, sheba_payee_id: null }],
  ["setAway", { away: "on", until: "2027-02-01" }, "PUT", "/v1/mentors/me", { vacation_mode: true, vacation_return_date: "2027-01-31T20:30:00.000Z" }],
  ["saveOffering", { offering_type: "session_1on1", title: "شبیه‌سازی مصاحبه", description: "با بازخورد", duration_minutes: "45", price: "۷۵۰٬۰۰۰", language: "fa", intake_questions: "هدف؟\nسابقه؟" }, "POST", "/v1/offerings",
    { title: "شبیه‌سازی مصاحبه", description: "با بازخورد", duration_minutes: 45, price_toman: 750_000, is_free: false, language: "fa", intake_questions: ["هدف؟", "سابقه؟"], offering_type: "session_1on1" }],
  ["saveHours", { rule_day: ["0", "2"], rule_start: ["17:00", "09:00"], rule_end: ["20:00", "12:00"], buffer_minutes: ["۲۰", "0"], daily_max_sessions: ["3", "1"], day_off: "2027-03-21", day_off_reason: "نوروز" }, "PUT", "/v1/mentors/me/availability",
    {
      rules: [
        { day_of_week: 0, start_time_local: "17:00", end_time_local: "20:00", buffer_minutes: 20, daily_max_sessions: 3 },
        { day_of_week: 2, start_time_local: "09:00", end_time_local: "12:00", buffer_minutes: 0, daily_max_sessions: 1 },
      ],
      exceptions: [{ exception_date: "2027-03-21", is_available: false, reason: "نوروز" }],
    }],
  ["waitForTimes", { mentor_id: ID, wait: "true" }, "PUT", `/v1/mentors/${ID}/waiting`],
  ["keepMentor", { mentor_id: ID, keep: "true" }, "PUT", `/v1/mentors/${ID}/favourite`],
  // the rest
  ["suggestMentors", { role_or_goal: "مدیر محصول شوم", skill: "مصاحبه", max_budget_toman: "۹۰۰٬۰۰۰", language: "fa" }, "POST", "/v1/mentors/guided-match",
    { role_or_goal: "مدیر محصول شوم", skill: "مصاحبه", max_budget_toman: 900_000, language: "fa" }],
  ["joinSession", { id: ID }, "POST", session("/join")],
  ["draftPreparation", { id: ID }, "POST", session("/preparation/draft")],
  ["draftNotes", { id: ID, raw_notes: "دربارهٔ نمونه‌کار و نتیجه حرف زدیم" }, "POST", session("/notes/draft"), { raw_notes: "دربارهٔ نمونه‌کار و نتیجه حرف زدیم" }],
];
const run = (name: Name, fields: Fields) => (actions[name] as (data: FormData) => Promise<{ ok: boolean; error?: { title: string; detail?: string; fields?: Record<string, string> } }>)(form(fields));

it("tests every action there is", () => {
  expect(CASES.map(([name]) => name as string).concat("chooseWorkspace").sort()).toEqual(Object.keys(actions).sort());
});

describe.each(CASES)("%s", (name, fields, method, path, body) => {
  it("sends what the person gave, as the API takes it", async () => {
    answer(200, {});
    await run(name, fields).catch((left: unknown) => expect(left).toBeInstanceOf(Left));
    expect(request).toMatchObject({ method, path });
    expect(request?.body).toEqual(body);
    expect(request?.headers).toMatchObject({ Authorization: "Bearer person-token", "Accept-Language": "fa" });
    expect(differences(method, path, request?.body)).toEqual([]);
    expect(next.refresh).toHaveBeenCalled();
  });

  it("says in the person's language why the API refused, and keeps the page", async () => {
    problem(409, "wrong_status");
    expect(await run(name, fields)).toMatchObject({ ok: false, error: { title: "در این مرحله نمی‌شود این کار را انجام داد" } });
    next.locale = "en";
    const said = await run(name, fields);
    expect(said).toMatchObject({ ok: false, error: { title: translator("errors.codes", "en")("wrong_status" as never) } });
    expect(JSON.stringify(said)).not.toContain("internal words");
    expect(next.refresh).not.toHaveBeenCalled();
  });

  it("says that nothing was done when the API is down", async () => {
    answer(502, "<html>Bad gateway</html>");
    expect(await run(name, fields)).toMatchObject({ ok: false, error: { title: "مشکلی پیش آمد", detail: "درخواست انجام نشد. کمی بعد دوباره امتحان کنید." } });
  });
});

describe("an id from the page", () => {
  const withId = CASES.flatMap(([name, fields, , path]) =>
    Object.entries(fields).flatMap(([field, value]) => (typeof value === "string" && path.split("/").includes(value) ? [[name, field, fields] as const] : [])),
  );
  it.each(withId)("%s refuses another address as %s", async (name, field, fields) => {
    answer(200, {});
    for (const bad of ["../", "x/../../other", "%2e%2e%2f", "a/b", "a?b", "a#b", ".", "..", ""]) {
      await expect(run(name, { ...fields, [field]: bad })).rejects.toThrow(`Invalid ${field}`);
    }
    expect(fetch).not.toHaveBeenCalled();
  });
});

describe("a wrong field", () => {
  it("is marked where the person typed it", async () => {
    problem(422, "validation_error", [{ name: "body.rules.0.start_time_local" }, { name: "body.title" }]);
    expect(await run("saveOffering", { title: "x", price: "0" })).toMatchObject({
      error: { title: "موردهای مشخص‌شده را بررسی کنید", fields: { start_time_local: "این مورد درست نیست", title: "این مورد درست نیست" } },
    });
  });
});

describe("prices set by a mentor", () => {
  const offering = { offering_type: "session_1on1", title: "Mock interview", duration_minutes: "45", language: "en" };
  const group = { topic: "Practice interviews", date: "2027-01-10", start: "18:00", end: "19:00", capacity: "6" };

  it.each([
    undefined, "", "   ", "۲۵۰٬۰۰۰ تومان", "1e5", "0x00", "0.75", "-0.1", "۰٫۵", "۲۵٬۰۰", ",", "1,,000",
    "1,234٬567", "0</input>", "2147483648", "9007199254740993",
  ])("keeps an invalid price (%s) on the form without writing or announcing success", async (price) => {
    answer(204);
    const input: Fields = price === undefined ? {} : { price };
    for (const locale of ["fa", "en"] as const) {
      next.locale = locale;
      const message = expect.stringContaining(locale === "fa" ? "تومان" : "toman");
      for (const fields of [offering, { ...offering, id: ID }]) {
        expect(await run("saveOffering", { ...fields, ...input })).toMatchObject({
          ok: false, error: { status: 422, fields: { price_toman: message } },
        });
      }
      expect(await run("planGroup", { ...group, ...input })).toMatchObject({
        ok: false, error: { status: 422, fields: { price_per_seat_toman: message } },
      });
    }
    expect(fetch).not.toHaveBeenCalled();
    expect(next.refresh).not.toHaveBeenCalled();
  });

  it.each([
    ["0", 0], ["۰", 0], ["٠", 0], ["٢٥٠ ٠٠٠", 250_000], [" ۲٬۵۰۰٬۰۰۰ ", 2_500_000], ["2,147,483,647", 2_147_483_647],
  ] as const)("sets the exact amount for %s and only treats zero as free", async (price, amount) => {
    answer(201, { id: ID });
    const body = { price_toman: amount, is_free: amount === 0 };
    expect(await run("saveOffering", { ...offering, price })).toMatchObject({ ok: true });
    expect(request).toMatchObject({ method: "POST", path: "/v1/offerings", body });
    expect(await run("saveOffering", { ...offering, id: ID, price })).toMatchObject({ ok: true });
    expect(request).toMatchObject({ method: "PUT", path: `/v1/offerings/${ID}`, body });
    await expect(run("planGroup", { ...group, price })).rejects.toThrow(`/office-hours/${ID}`);
    expect(request).toMatchObject({ method: "POST", path: "/v1/office-hours", body: { price_per_seat_toman: amount } });
  });
});

describe("paying", () => {
  const PAY = "https://pay.example/checkout/1";
  it.each([
    ["book", { hold_id: ID, pre_session_goal: "هدف من روشن است" }],
    ["askQuestion", { offering_id: ID, question_text: "چه نمونه‌کاری بسازم؟" }],
    ["takeSeat", { id: ID }],
  ] as const)("%s goes to the payment page and is charged to the workspace on the page", async (name, fields) => {
    answer(201, { id: ID, booking_id: ID, checkout_url: PAY });
    await expect(run(name, fields)).rejects.toThrow(PAY);
    // not the workspace of an old cookie
    expect(request?.headers["X-Resana-Org"]).toBe("org_1");
  });

  it("asks for a workspace in words when nobody is there to pay", async () => {
    problem(409, "workspace_required");
    expect(await run("book", { hold_id: ID })).toMatchObject({ error: { title: "انتخاب کنید از کدام فضای کاری پرداخت شود" } });
  });

  it.each([
    ["book", { hold_id: ID }, `/sessions/${ID}`],
    ["askQuestion", { offering_id: ID }, `/questions/${ID}`],
  ] as const)("%s opens the free result at once", async (name, fields, page) => {
    answer(201, { id: ID, booking_id: ID, checkout_url: null });
    next.locale = "en";
    await expect(run(name, fields)).rejects.toThrow(`/en${page}`);
  });
});

it("opens what was made", async () => {
  answer(201, { id: ID, hold_id: OTHER });
  await expect(run("holdTime", { offering_id: ID, start: START })).rejects.toThrow(`/booking/${OTHER}`);
  await expect(run("planGroup", { topic: "گفت‌وگو", price: "0" })).rejects.toThrow(`/office-hours/${ID}`);
});

it("signs in again when the session is over", async () => {
  problem(401, "unauthenticated");
  await expect(run("cancelSession", { id: ID, reason: "x" })).rejects.toThrow("/api/auth/login");
});

it("takes back with the same button", async () => {
  answer(204);
  await run("waitForTimes", { mentor_id: ID, wait: "false" });
  expect(request).toMatchObject({ method: "DELETE", path: `/v1/mentors/${ID}/waiting` });
  await run("keepMentor", { mentor_id: ID, keep: "false" });
  expect(request).toMatchObject({ method: "DELETE", path: `/v1/mentors/${ID}/favourite` });
  await run("setAway", { away: "", until: "2027-02-01" });
  expect(request?.body).toEqual({ vacation_mode: false, vacation_return_date: null });
});

it("changes an offering that is there, and makes a profile that is not", async () => {
  answer(200, {});
  await run("saveOffering", { id: ID, title: "گفت‌وگو", price: "۰" });
  expect(request).toMatchObject({ method: "PUT", path: `/v1/offerings/${ID}`, body: { price_toman: 0, is_free: true } });
  await run("saveProfile", { display_name: "آرش کیانی" });
  expect(request).toMatchObject({ method: "POST", path: "/v1/mentors/me" });
});

it("uses one break for the whole week when the person did not split it", async () => {
  answer(200, {});
  await run("saveHours", { rule_day: ["0", "1"], rule_start: ["17:00", "17:00"], rule_end: ["20:00", "20:00"], buffer_minutes: "15", daily_max_sessions: "2" });
  const { rules } = request?.body as { rules: { buffer_minutes: number; daily_max_sessions: number }[] };
  expect(rules.map((rule) => [rule.buffer_minutes, rule.daily_max_sessions])).toEqual([[15, 2], [15, 2]]);
});

it("remembers only a workspace the person belongs to", async () => {
  expect(await actions.chooseWorkspace(form({ org_id: "org_strange" }))).toMatchObject({ ok: false, error: { status: 403 } });
  expect(next.set).not.toHaveBeenCalled();
  expect(await actions.chooseWorkspace(form({ org_id: "org_2" }))).toEqual({ ok: true });
  expect(next.set).toHaveBeenCalledWith(expect.any(String), "org_2", expect.objectContaining({ httpOnly: true, sameSite: "lax" }));
});

it("has words in both languages for every reason the API refuses with", () => {
  const source = path.resolve(import.meta.dirname, "../../../api/src");
  const code = readdirSync(source, { recursive: true, encoding: "utf8" })
    .filter((file) => file.endsWith(".py"))
    .map((file) => readFileSync(path.join(source, file), "utf8"))
    .join("\n");
  const codes = new Set([...code.matchAll(/Problem\(\s*\d+,\s*"([a-z_-]+)"/g)].map((found) => String(found[1])));
  expect(codes.size).toBeGreaterThan(30);
  // the calendar feed answers a calendar program, not a person
  const elsewhere = ["bad_calendar_link"];
  for (const locale of ["fa", "en"] as const) {
    const t = translator("errors.codes", locale);
    expect([...codes].filter((one) => !elsewhere.includes(one) && !t.has(one as never))).toEqual([]);
  }
});
