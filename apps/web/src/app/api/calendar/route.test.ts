// @vitest-environment node
import { once } from "node:events";
import { createServer } from "node:http";
import { afterEach, expect, it, vi } from "vitest";
import { SESSION_COOKIE } from "@/lib/constants";
import { GET } from "./route";

const jar = vi.hoisted(() => new Map<string, { value: string }>());
vi.mock("next/headers", () => ({ cookies: async () => jar }));

afterEach(() => {
  jar.clear();
  vi.unstubAllEnvs();
});

it("keeps calendar downloads private and accepts only a calendar media type", async () => {
  const calendar = "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nEND:VCALENDAR\r\n";
  const requests: string[] = [];
  let status = 200;
  let mime = "text/calendar; charset=utf-8";
  const service = createServer((req, res) => {
    requests.push(req.method + " " + req.url);
    res.writeHead(status, { "content-type": mime });
    res.end(calendar);
  });
  service.listen(0, "127.0.0.1");
  await once(service, "listening");
  try {
    const address = service.address();
    if (!address || typeof address === "string") throw new Error("An HTTP listener is required");
    vi.stubEnv("ENVIRONMENT", "development");
    vi.stubEnv("API_INTERNAL_URL", "http://127.0.0.1:" + address.port);
    expect((await GET()).status).toBe(401);
    expect(requests).toHaveLength(0);
    jar.set(SESSION_COOKIE, { value: "test-calendar" });
    const download = await GET();
    expect(requests).toEqual(["GET /v1/me/calendar.ics"]);
    expect(await download.text()).toBe(calendar);
    expect(download.headers.get("Cache-Control")).toBe("private, no-store");
    expect(download.headers.get("Content-Disposition")).toContain("tajrobe.ics");
    for (status of [206, 401, 403, 500]) {
      const response = await GET();
      expect(response.status).toBe(status === 401 || status === 403 ? status : 503);
      expect(await response.text()).toBe("");
    }
    status = 200;
    for (mime of ["text/html", "text/calendar-report"]) {
      expect((await GET()).status).toBe(503);
    }
    mime = "Text/Calendar; charset=UTF-8";
    expect((await GET()).status).toBe(200);
  } finally {
    service.close();
    service.closeAllConnections();
  }
});
