import { execFileSync } from "node:child_process";
import { type Browser, expect, type Page, test } from "@playwright/test";
import { CORE, faults, look, newPerson, submit } from "./support";

const MENTOR = "نگار حسینی";
let mentor: Page;
let mentee: Page;
let mentorPath = "";
let sessionPath = "";

/** Two more mentors, so that lists, filters and the match have something to choose from. */
const OTHERS = [
  ["آرش کیانی", "مهندس ارشد بک‌اند؛ همراه مهندس‌های تازه‌کار", "نرم‌افزار", "۷", "پایتون، پایگاه داده، مصاحبهٔ فنی", "مرور کد و معماری", "۶۰۰٬۰۰۰"],
  ["سمیرا نوری", "طراح محصول در یک فروشگاه اینترنتی", "تجارت الکترونیک", "۵", "طراحی محصول، پژوهش کاربر، نمونه‌کار", "بررسی نمونه‌کار", "۰"],
] as const;

async function otherMentor(browser: Browser, [name, headline, industry, years, skills, title, price]: (typeof OTHERS)[number]) {
  const page = await newPerson(browser, name, "/mentor");
  for (const [field, value] of Object.entries({
    display_name: name,
    headline,
    bio: "در جلسه با مثال‌های کار خودم کمک می‌کنم و در پایان قدم‌های بعدی را با هم می‌نویسیم.",
    industry,
    years_experience: years,
    skills,
    meeting_url: "https://meet.jit.si/tajrobe-journey",
  })) {
    await page.locator(`[name="${field}"]`).fill(value);
  }
  await submit(page, "display_name");
  await expect(page.locator('a[href^="/mentors/"]').first()).toBeVisible();
  await page.goto("/mentor/offerings");
  const add = page.locator("form").last();
  await add.locator('[name="offering_type"]').selectOption("session_1on1");
  await add.locator('[name="title"]').fill(title);
  await add.locator('[name="description"]').fill("با هم مرور می‌کنیم و قدم بعدی را روشن می‌کنیم");
  await add.locator('[name="price"]').fill(price);
  await add.locator('button[type="submit"]').click();
  await expect(page.getByRole("heading", { name: title })).toBeVisible();
  await page.goto("/mentor/availability");
  const adders = page.getByRole("button", { name: /^افزودن/ });
  for (const day of [0, 2, 4]) await adders.nth(day).click();
  await submit(page, "buffer_minutes");
  await expect(page.getByText("ذخیره شد").first()).toBeVisible();
  await page.context().close();
}

/** People who write in English and hold their sessions in English, for the English pages. */
const ENGLISH = [
  ["Daniel Reed", "Staff engineer who moved from support to backend", "Software", "9", "Python, System design, Interviews", ["Career change talk", "Mock interview"]],
  ["Maya Collins", "Product designer at an online marketplace", "E-commerce", "6", "Product design, User research, Portfolio", ["Portfolio review"]],
  ["Oliver Grant", "Data analyst who trains first-time managers", "Finance", "12", "Leadership, SQL, Presentations", ["First ninety days as a manager"]],
] as const;

async function englishMentor(browser: Browser, [name, headline, industry, years, skills, titles]: (typeof ENGLISH)[number]) {
  const page = await newPerson(browser, name, "/en/mentor");
  for (const [field, value] of Object.entries({
    display_name: name,
    headline,
    bio: "I work with examples from your own job, and we end every session with a short list of next steps.",
    industry,
    years_experience: years,
    skills,
    meeting_url: "https://meet.jit.si/tajrobe-journey",
  })) {
    await page.locator(`[name="${field}"]`).fill(value);
  }
  await submit(page, "display_name");
  const own = page.locator('a[href^="/en/mentors/"]').first();
  await expect(own).toBeVisible();
  const path = (await own.getAttribute("href")) ?? "";
  await page.goto("/en/mentor/offerings");
  const add = page.locator("form").last();
  for (const [i, title] of titles.entries()) {
    await add.locator('[name="offering_type"]').selectOption("session_1on1");
    await add.locator('[name="title"]').fill(title);
    await add.locator('[name="description"]').fill("Real examples and one clear next step");
    await add.locator('[name="price"]').fill(i ? "600000" : "0");
    await add.locator('[name="language"]').selectOption("en");
    await add.locator('button[type="submit"]').click();
    await expect(page.getByRole("heading", { name: title })).toBeVisible();
  }
  await page.goto("/en/mentor/availability");
  const adders = page.getByRole("button", { name: /^Add hours/ });
  for (const day of [0, 1, 2, 4, 5]) await adders.nth(day).click();
  await submit(page, "buffer_minutes");
  await expect(page.getByText("Saved").first()).toBeVisible();
  return { page, path };
}

/** A free time of the first offering, as the mentee books it. */
async function bookFree(page: Page, goal: string): Promise<string> {
  await page.goto(mentorPath);
  await page.getByRole("link", { name: "دیدن زمان‌های آزاد" }).first().click();
  await expect(page.locator('[name="start"]').first()).toBeAttached();
  await page.locator('[name="start"]').first().check({ force: true });
  await submit(page, "start");
  await page.waitForURL("**/booking/**");
  await page.locator('[name="pre_session_goal"]').fill(goal);
  await submit(page, "pre_session_goal");
  await page.waitForURL("**/sessions/**");
  return new URL(page.url()).pathname;
}

test.describe.configure({ mode: "serial" });
test.afterAll(async () => {
  await mentor?.context().close();
  await mentee?.context().close();
});

test("someone becomes a mentor and opens their hours", async ({ browser }) => {
  mentor = await newPerson(browser, MENTOR, "/mentor");
  await look(mentor, "mentor-new");
  await mentor.locator('[name="display_name"]').fill(MENTOR);
  await mentor.locator('[name="headline"]').fill("مدیر محصول با ده سال تجربه در فین‌تک");
  await mentor.locator('[name="bio"]').fill("از پشتیبانی شروع کردم و حالا تیم محصول را هدایت می‌کنم. دربارهٔ تغییر مسیر شغلی کمک می‌کنم.");
  await mentor.locator('[name="industry"]').fill("فناوری مالی");
  await mentor.locator('[name="years_experience"]').fill("۱۰");
  await mentor.locator('[name="skills"]').fill("مدیریت محصول، مصاحبه");
  await mentor.locator('[name="meeting_url"]').fill("https://meet.jit.si/tajrobe-journey");
  await submit(mentor, "display_name");
  await expect(mentor.locator('a[href^="/mentors/"]').first()).toBeVisible();
  mentorPath = (await mentor.locator('a[href^="/mentors/"]').first().getAttribute("href")) ?? "";
  await look(mentor, "mentor-profile");

  await mentor.goto("/mentor/offerings");
  const add = mentor.locator("form").last();
  for (const [kind, title, price] of [
    ["session_1on1", "گفت‌وگوی تغییر مسیر شغلی", "۰"],
    ["session_1on1", "شبیه‌سازی مصاحبه", "۷۵۰٬۰۰۰"],
    ["short_question", "یک سؤال کوتاه", "۰"],
  ] as const) {
    await add.locator('[name="offering_type"]').selectOption(kind);
    await add.locator('[name="title"]').fill(title);
    await add.locator('[name="description"]').fill("با مثال‌های واقعی و قدم بعدی مشخص");
    await add.locator('[name="price"]').fill(price);
    await add.locator('button[type="submit"]').click();
    await expect(mentor.getByRole("heading", { name: title })).toBeVisible();
  }
  await look(mentor, "mentor-offerings");

  await mentor.goto("/mentor/availability");
  const adders = mentor.getByRole("button", { name: /^افزودن/ });
  for (let day = 0; day < 7; day++) await adders.nth(day).click();
  await submit(mentor, "buffer_minutes");
  await expect(mentor.getByText("ذخیره شد").first()).toBeVisible();
  await mentor.reload();
  await expect(mentor.locator('[name="rule_start"]')).toHaveCount(7);
  await look(mentor, "mentor-hours");
  // breaks and the most sessions for each day of their own
  await mentor.getByRole("checkbox").first().click();
  await expect(mentor.locator('[name="buffer_minutes"]')).toHaveCount(7);
  await mentor.locator('[name="buffer_minutes"]').first().fill("20");
  await submit(mentor, "rule_start");
  await expect(mentor.getByText("ذخیره شد").first()).toBeVisible();
  await mentor.reload();
  await expect(mentor.locator('[name="buffer_minutes"]').first()).toHaveValue("۲۰");
  await look(mentor, "mentor-hours-each-day");
});

test("two more mentors open their hours", async ({ browser }) => {
  for (const other of OTHERS) await otherMentor(browser, other);
});

test("a visitor finds the mentor without an account", async ({ page }) => {
  await page.goto("/mentors");
  await look(page, "mentors");
  await page.goto(mentorPath);
  await expect(page.getByRole("heading", { level: 1, name: MENTOR })).toBeVisible();
  await look(page, "mentor-public");
});

test("a person books a free session and both sides see it", async ({ browser }) => {
  mentee = await newPerson(browser, "کاوه مرادی", mentorPath);
  await mentee.getByRole("link", { name: "دیدن زمان‌های آزاد" }).first().click();
  await expect(mentee.locator('[name="start"]').first()).toBeAttached();
  await look(mentee, "mentor-times");
  await mentee.locator('[name="start"]').last().check({ force: true });
  await submit(mentee, "start");
  await mentee.waitForURL("**/booking/**");
  await look(mentee, "booking");
  await mentee.locator('[name="pre_session_goal"]').fill("می‌خواهم از پشتیبانی به مدیریت محصول بروم و نمی‌دانم از کجا شروع کنم.");
  await submit(mentee, "pre_session_goal");
  await mentee.waitForURL("**/sessions/**");
  sessionPath = new URL(mentee.url()).pathname;
  await look(mentee, "session-mentee");
  await mentee.goto("/sessions");
  await expect(mentee.getByRole("link", { name: /گفت‌وگوی تغییر مسیر/ })).toBeVisible();
  await look(mentee, "sessions");
  await mentor.goto(sessionPath);
  await expect(mentor.getByText("می‌خواهم از پشتیبانی به مدیریت محصول بروم")).toBeVisible();
  await look(mentor, "session-mentor");
});

test("a person searches, asks for a match and keeps a mentor", async () => {
  await mentee.goto("/mentors/favourites");
  await look(mentee, "favourites-empty");
  await mentee.goto("/mentors?years=5&sort=experience");
  await expect(mentee.getByRole("link", { name: MENTOR }).first()).toBeVisible();
  await look(mentee, "mentors-filtered");
  await mentee.goto("/mentors");
  await mentee.locator("details", { has: mentee.locator('[name="role_or_goal"]') }).locator("summary").click();
  await mentee.locator('[name="role_or_goal"]').fill("می‌خواهم مدیر محصول شوم");
  await mentee.locator('[name="skill"]').fill("مدیریت محصول");
  await submit(mentee, "role_or_goal");
  const matches = mentee.locator("form", { has: mentee.locator('[name="role_or_goal"]') }).locator("xpath=..").locator("ol");
  await expect(matches.getByRole("link", { name: MENTOR })).toBeVisible({ timeout: 40_000 });
  await look(mentee, "mentors-match");
  await mentee.goto("/mentors");
  for (const name of [MENTOR, OTHERS[1][0]]) {
    const heart = mentee.getByRole("button", { name: new RegExp(`: ${name}$`) }).first();
    await heart.click();
    await expect(heart).toHaveAttribute("aria-pressed", "true");
  }
  await mentee.goto("/mentors/favourites");
  await expect(mentee.getByRole("link", { name: MENTOR })).toBeVisible();
  await look(mentee, "favourites");
  await mentee.locator(".feature-menu-trigger").click();
  await expect(mentee.getByRole("menu")).toBeVisible();
  await look(mentee, "menu-open", false);
  await mentee.keyboard.press("Escape");
});

test("the mentee gets ready and the mentor reads it", async () => {
  await mentee.goto(sessionPath);
  await expect(mentee.locator('a[href^="https://calendar.google.com/"]')).toBeVisible();
  await mentee.locator('[name="situation"]').fill("سه سال در پشتیبانی مشتری کار کرده‌ام و یک دورهٔ مدیریت محصول گذرانده‌ام.");
  await mentee.locator('[name="questions"]').fill("اولین نمونه‌کارم چه باشد؟\nکدام تجربه‌ام به کار می‌آید؟");
  await submit(mentee, "questions");
  await mentee.reload();
  await expect(mentee.locator('[name="questions"]')).toHaveValue(/کدام تجربه‌ام/);
  await look(mentee, "session-prepare");
  await mentor.goto(sessionPath);
  await expect(mentor.getByText("اولین نمونه‌کارم چه باشد؟")).toBeVisible();
  await look(mentor, "session-prepared-mentor");
});

test("a paid session says clearly that it needs a workspace", async () => {
  await mentee.goto(mentorPath);
  await mentee.getByRole("link", { name: "دیدن زمان‌های آزاد" }).nth(1).click();
  await mentee.waitForURL(/offering=/);
  await mentee.locator('[name="start"]').first().check({ force: true });
  await submit(mentee, "start");
  await mentee.waitForURL("**/booking/**");
  await expect(mentee.locator('[name="pre_session_goal"]')).toHaveCount(0);
  await look(mentee, "booking-no-workspace");
});

test("a question is asked and answered", async () => {
  await mentee.goto(mentorPath);
  await mentee.locator('a[href*="/questions/new"]').first().click();
  await expect(mentee.locator('[name="question_text"]')).toBeVisible();
  await look(mentee, "question-new");
  await mentee.locator('[name="question_text"]').fill("برای اولین نقش مدیر محصول، چه نمونه‌کاری بسازم؟");
  await submit(mentee, "question_text");
  await mentee.waitForURL(/\/questions\/[0-9a-f-]{36}$/);
  const path = new URL(mentee.url()).pathname;
  await mentor.goto("/questions?role=mentor");
  await look(mentor, "questions-mentor");
  await mentor.goto(path);
  await mentor.locator('[name="answer_text"]').fill("یک مسئلهٔ واقعی از کار فعلی خود را تا راه‌حل بنویسید.");
  await submit(mentor, "answer_text");
  await expect(mentor.locator('[name="answer_text"]')).toHaveCount(0);
  await mentee.reload();
  await expect(mentee.getByText("یک مسئلهٔ واقعی از کار فعلی")).toBeVisible();
  await look(mentee, "question-answered");
});

test("a group session is planned and joined", async () => {
  await mentor.goto("/mentor/group");
  await look(mentor, "group-new");
  await mentor.locator('[name="topic"]').fill("پرسش و پاسخ ورود به مدیریت محصول");
  await mentor.locator('textarea[name="description"]').fill("یک ساعت گفت‌وگوی گروهی دربارهٔ اولین نقش.");
  await mentor.locator("form button[aria-haspopup]").first().click();
  await mentor.locator("[role=dialog] button:not([disabled])").filter({ hasText: /^[۰-۹]+$/ }).last().click();
  await mentor.locator('[name="start"]').selectOption("21:00");
  await mentor.locator('[name="end"]').selectOption("22:00");
  await submit(mentor, "topic");
  await mentor.waitForURL(/\/office-hours\/[0-9a-f-]{36}$/);
  await mentee.goto(new URL(mentor.url()).pathname);
  await mentee.locator('[name="question_text"]').fill("رزومه مهم‌تر است یا نمونه‌کار؟");
  await submit(mentee, "question_text");
  await expect(mentee.getByText("رزومه مهم‌تر است یا نمونه‌کار؟")).toBeVisible();
  await look(mentee, "group-joined");
  await mentor.reload();
  await expect(mentor.getByText("رزومه مهم‌تر است یا نمونه‌کار؟")).toBeVisible();
  await mentee.goto("/office-hours");
  await look(mentee, "groups");
});

test("after the session the mentor writes the next steps", async () => {
  // a session cannot be waited for, so the clock of this one row is set back where the test may reach the database
  test.skip(!process.env.TEST_PSQL_URL, "TEST_PSQL_URL is not set");
  const path = await bookFree(mentee, "می‌خواهم نمونه‌کارم را با هم مرور کنیم.");
  const id = path.split("/").pop() ?? "";
  expect(id).toMatch(/^[0-9a-f-]{36}$/);
  execFileSync("psql", [
    process.env.TEST_PSQL_URL ?? "",
    "-v",
    "ON_ERROR_STOP=1",
    "-c",
    `UPDATE session_bookings SET start_time_utc = now() - interval '2 hours', end_time_utc = now() - interval '1 hour' WHERE id = '${id}'`,
  ]);
  await mentor.goto(path);
  await mentor.locator('[name="mentor_notes"]').fill("نمونه‌کار شما مسئله را روشن می‌گوید. نتیجه را با عدد بنویسید و تصمیم‌های خودتان را پررنگ کنید.");
  await mentor.locator('[name="step_title"]').first().fill("نوشتن نتیجهٔ پروژه با عدد");
  await mentor.getByRole("button", { name: "افزودن قدم" }).click();
  await mentor.locator('[name="step_title"]').nth(1).fill("فرستادن نسخهٔ تازه برای بازبینی");
  await submit(mentor, "mentor_notes");
  await expect(mentor.getByText("ذخیره شد").first()).toBeVisible();
  await mentor.reload();
  await expect(mentor.locator('[name="step_title"]')).toHaveCount(2);
  await look(mentor, "session-notes-mentor");
  await mentee.goto(path);
  await expect(mentee.getByText("فرستادن نسخهٔ تازه برای بازبینی")).toBeVisible();
  await look(mentee, "session-notes");
});

test("the booked session can be cancelled, and the account pages work", async () => {
  await mentee.goto(sessionPath);
  await mentee.locator("details", { has: mentee.locator('[name="reason"]') }).first().locator("summary").click();
  const cancel = mentee.locator("form", { has: mentee.locator('[name="reason"]') }).first();
  await cancel.locator('[name="reason"]').fill("برنامه‌ام تغییر کرد");
  await cancel.locator('button[type="submit"]').click();
  await expect(cancel).toHaveCount(0);
  await look(mentee, "session-cancelled");
  await mentee.goto("/account");
  await look(mentee, "account");
  const file = await mentee.request.get("/api/export");
  expect(file.status()).toBe(200);
  expect(await file.text()).toContain("برای اولین نقش مدیر محصول");
  await mentor.goto("/earnings");
  await look(mentor, "earnings");
  expect((await mentee.goto("/console"))?.status()).toBeLessThan(500);
  await expect(mentee.locator("form [name='transfer_ref']")).toHaveCount(0);
});

test("pages work in English, in light mode and on a phone", async ({ browser }) => {
  const state = await mentor.context().storageState();
  for (const [name, path, options] of [
    ["en-start", "/en", { viewport: { width: 1440, height: 900 } }],
    ["en-docs", "/en/docs", { viewport: { width: 1440, height: 900 } }],
    ["fa-start", "/", { viewport: { width: 1440, height: 900 } }],
    ["fa-docs", "/docs", { viewport: { width: 1440, height: 900 } }],
    ["mobile-start", "/", { viewport: { width: 390, height: 844 } }],
    ["mobile-mentors", "/mentors", { viewport: { width: 390, height: 844 } }],
    ["mobile-mentor", mentorPath, { viewport: { width: 390, height: 844 } }],
    ["mobile-profile", "/mentor", { viewport: { width: 390, height: 844 } }],
    ["mobile-hours", "/mentor/availability", { viewport: { width: 390, height: 844 } }],
    ["mobile-sessions", "/sessions?role=mentor", { viewport: { width: 390, height: 844 } }],
    ["mobile-session", sessionPath, { viewport: { width: 390, height: 844 } }],
  ] as const) {
    const context = await browser.newContext({ ...options, storageState: state, locale: path.startsWith("/en") ? "en-US" : "fa-IR", timezoneId: "Asia/Tehran" });
    const page = await context.newPage();
    await page.goto(path);
    await look(page, name);
    await context.close();
  }
  const light = await browser.newContext({ storageState: state, locale: "fa-IR", viewport: { width: 1440, height: 900 } });
  const page = await light.newPage();
  await page.goto("/mentor");
  await page.locator("header button[aria-haspopup=menu]:has(.lucide-moon)").first().click();
  await page.getByRole("menuitemradio").first().click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await look(page, "light-profile");
  for (const [name, path] of [
    ["light-start", "/"],
    ["light-sessions", "/sessions?role=mentor"],
    ["light-mentors", "/mentors"],
    ["light-mentor-public", mentorPath],
  ] as const) {
    await page.goto(path);
    await look(page, name);
  }
  await light.close();
});

test("people who work in English find each other", async ({ browser }) => {
  const daniel = await englishMentor(browser, ENGLISH[0]);
  for (const other of ENGLISH.slice(1)) await (await englishMentor(browser, other)).page.context().close();
  const person = await newPerson(browser, "Emma Clarke", daniel.path);
  await person.getByRole("link", { name: "See open times" }).first().click();
  await expect(person.locator('[name="start"]').first()).toBeAttached();
  await person.locator('[name="start"]').last().check({ force: true });
  await submit(person, "start");
  await person.waitForURL("**/booking/**");
  await person.locator('[name="pre_session_goal"]').fill("I want to move from customer support to backend work and need a plan.");
  await submit(person, "pre_session_goal");
  await person.waitForURL("**/en/sessions/**");
  await look(person, "en-session");
  await person.goto("/en/mentors?language=en");
  await expect(person.getByRole("link", { name: ENGLISH[1][0] }).first()).toBeVisible();
  await look(person, "en-mentors");
  await person.goto(daniel.path);
  await look(person, "en-mentor-public");
  await person.context().close();
  await daniel.page.goto("/en/sessions?role=mentor");
  await expect(daniel.page.getByRole("link", { name: ENGLISH[0][5][0] })).toBeVisible();
  await look(daniel.page, "en-sessions");
  await daniel.page.goto("/en/mentor/availability");
  await look(daniel.page, "en-mentor-hours");
  await daniel.page.context().close();
});

test("signing out ends the session for the next person at this computer too", async ({ browser }) => {
  const page = await newPerson(browser, "رضا امینی", "/sessions");
  const context = page.context();
  const own = async () => (await context.cookies()).filter((cookie) => /^tajrobe_(session|refresh)$/.test(cookie.name));
  const before = await own();
  expect(before.map((cookie) => cookie.name).sort()).toEqual(["tajrobe_refresh", "tajrobe_session"]);
  await page.locator("header button[aria-haspopup=menu]").last().click();
  await page.getByRole("menuitem", { name: "خروج" }).click();
  await expect.poll(own).toEqual([]);
  await page.waitForLoadState();

  const signIn = page.locator('form[action^="/signin"], a[href^="/signup"]').first();
  await page.goto("/api/auth/refresh?returnTo=/sessions");
  await expect(signIn).toBeVisible();
  expect(new URL(page.url()).origin).toBe(new URL(CORE).origin);
  // a copy of the old cookie opens nothing either: Core ended that sign-in
  await context.addCookies(before.filter((cookie) => cookie.name === "tajrobe_refresh"));
  await page.goto("/api/auth/refresh?returnTo=/sessions");
  await expect(signIn).toBeVisible();
  expect(await own()).toEqual([]);
  await context.close();
});

test("no page seen above has an accessibility fault, a script error or sideways scrolling", () => {
  expect(faults).toEqual([]);
});
