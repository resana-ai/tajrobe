import { describe, expect, it } from "vitest";
import { googleCalendarLink } from "./calendar";

describe("googleCalendarLink", () => {
  it("gives the time in UTC and nothing but the title and our page", () => {
    const link = new URL(
      googleCalendarLink({
        title: "مرور رزومه & more",
        start: "2026-12-25T15:30:00+03:30",
        end: "2026-12-25T13:00:00Z",
        page: "https://tajrobe.example/sessions/1",
      }),
    );
    expect(link.host).toBe("calendar.google.com");
    expect(Object.fromEntries(link.searchParams)).toEqual({
      action: "TEMPLATE",
      text: "مرور رزومه & more",
      dates: "20261225T120000Z/20261225T130000Z",
      details: "https://tajrobe.example/sessions/1",
    });
  });
});
