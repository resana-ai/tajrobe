// @vitest-environment node
import { NextRequest } from "next/server";
import { beforeEach, describe, expect, it, vi } from "vitest";

/** The routes that carry files between the browser and the API: who may use them, what they send on, and what they never do. */
const jar = vi.hoisted(() => ({ values: {} as Record<string, string> }));
vi.mock("next/headers", () => ({
  cookies: async () => ({ get: (name: string) => (jar.values[name] ? { value: jar.values[name] } : undefined), has: (name: string) => name in jar.values }),
}));
vi.mock("next-intl/server", () => ({ getLocale: async () => "fa" }));

const ID = "0b5cf3a2-7d1e-4c58-9a3b-1f2e3d4c5b6a";
const OTHER = "7f1d2c3b-4a59-4687-8d9e-0a1b2c3d4e5f";
const SITE = "https://tajrobe.example";
const ESCAPES = ["../me", "..%2fme", "a/b", ".", "..", "x?y", "x#y", ""];

let asked: { url: string; init: RequestInit }[] = [];
function api(status: number, body?: BodyInit | null, headers?: HeadersInit) {
  asked = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string | URL, init: RequestInit = {}) => {
      asked.push({ url: String(url), init });
      return new Response(body ?? null, { status, headers });
    }),
  );
}
function down() {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => {
      throw new TypeError("fetch failed");
    }),
  );
}
const sentAs = () => new Headers(asked.at(-1)?.init.headers).get("authorization");

function upload(to: string, fields: Record<string, string | File>, headers: Record<string, string> = {}) {
  const body = new FormData();
  for (const [name, value] of Object.entries(fields)) body.set(name, value);
  return new NextRequest(`${SITE}${to}`, { method: "POST", body, headers: { host: "tajrobe.example", origin: SITE, ...headers } });
}

beforeEach(() => {
  jar.values = { tajrobe_session: "person-token" };
  asked = [];
});

describe("a document or a recording", () => {
  const file = new File(["%PDF-1.7"], "contract.pdf", { type: "application/pdf" });

  it("refuses another site, and a person who is not signed in", async () => {
    api(201);
    const { POST } = await import("./uploads/route");
    for (const origin of ["https://evil.example", "null"]) {
      expect((await POST(upload("/api/uploads", { file }, { origin }))).status).toBe(403);
    }
    jar.values = {};
    expect((await POST(upload("/api/uploads", { file }))).status).toBe(401);
    expect(fetch).not.toHaveBeenCalled();
  });

  it("goes on with its name and the person's token", async () => {
    api(201, JSON.stringify({ id: "file_1" }), { "content-type": "application/json" });
    const { POST } = await import("./uploads/route");
    const answer = await POST(upload("/api/uploads", { file }));
    expect(await answer.json()).toEqual({ id: "file_1" });
    expect(asked[0]?.url).toMatch(/\/v1\/files$/);
    expect(sentAs()).toBe("Bearer person-token");
    expect(((asked[0]?.init.body as FormData).get("file") as File).name).toBe("contract.pdf");
  });

  it("is stopped when it is too large, missing, or when the API is down", async () => {
    api(201);
    const { POST } = await import("./uploads/route");
    expect((await POST(upload("/api/uploads", { file }, { "content-length": String(11 * 1024 * 1024) }))).status).toBe(413);
    expect((await POST(upload("/api/uploads", { file: new File([new Uint8Array(10 * 1024 * 1024 + 1)], "x.pdf") }))).status).toBe(413);
    expect((await POST(upload("/api/uploads", { file: "text" }))).status).toBe(413);
    expect(fetch).not.toHaveBeenCalled();
    down();
    expect((await POST(upload("/api/uploads", { file }))).status).toBe(504);
  });
});

describe("opening a file", () => {
  const open = async (path: string) => {
    const { GET } = await import("./open/[...path]/route");
    return GET(new Request(`${SITE}/api/open/${path}`), { params: Promise.resolve({ path: path.split("/") }) });
  };
  it("sends the browser to the short-lived address Core gave", async () => {
    api(200, JSON.stringify({ url: "https://files.example/signed" }));
    for (const path of [`bookings/${ID}/files/file_1`, `questions/${ID}/audio/answer`]) {
      const answer = await open(path);
      expect([answer.status, answer.headers.get("location"), answer.headers.get("cache-control")]).toEqual([303, "https://files.example/signed", "no-store"]);
      expect(asked.at(-1)?.url).toMatch(new RegExp(`/v1/${path}$`));
    }
  });
  it("opens nothing else, and passes a refusal on", async () => {
    api(200, "{}");
    for (const path of [...ESCAPES, "me/export", `bookings/${ID}`, `questions/${ID}/audio/all`, `bookings/${ID}/files/../../me`]) expect((await open(path)).status).toBe(404);
    expect(fetch).not.toHaveBeenCalled();
    api(403, "{}");
    expect((await open(`bookings/${OTHER}/files/file_1`)).status).toBe(403);
  });
});

describe("everything about the person", () => {
  it("comes as a file, without the workspace", async () => {
    api(200, JSON.stringify({ things: [1] }));
    jar.values.tajrobe_org = "org_1";
    const { GET } = await import("./export/route");
    const answer = await GET();
    expect(answer.headers.get("content-disposition")).toContain('filename="tajrobe-data.json"');
    expect(answer.headers.get("cache-control")).toBe("no-store");
    expect(await answer.json()).toEqual({ things: [1] });
    expect(new Headers(asked[0]?.init.headers).has("x-resana-org")).toBe(false);
  });

  it("is no file when the API refuses", async () => {
    api(503, "{}");
    const { GET } = await import("./export/route");
    const answer = await GET();
    expect(answer.status).toBe(503);
    expect(answer.headers.get("content-disposition")).toBeNull();
  });
});
