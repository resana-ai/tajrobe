import { createTranslator } from "next-intl";
import { describe, expect, it } from "vitest";
import en from "./messages/en.json";
import fa from "./messages/fa.json";

function flat(value: unknown, prefix = ""): Record<string, string> {
  if (typeof value === "string") return { [prefix]: value };
  return Object.entries(value as Record<string, unknown>).reduce(
    (all, [key, inner]) => ({ ...all, ...flat(inner, prefix ? `${prefix}.${key}` : key) }),
    {},
  );
}

/** Names of the values a message needs. Every second level of braces is the text of a choice, not a value. */
function placeholders(text: string): string[] {
  const names = new Set<string>();
  let depth = 0;
  for (const [index, char] of [...text].entries()) {
    if (char === "}") depth -= 1;
    if (char !== "{") continue;
    depth += 1;
    const name = /^\{\s*(\w+)/.exec([...text].slice(index).join(""))?.[1];
    if (depth % 2 === 1 && name) names.add(name);
  }
  return [...names].sort();
}

describe("messages", () => {
  const english = flat(en);
  const persian = flat(fa);

  it("uses English plurals and localized Persian numbers for mentor directory counts", () => {
    const englishLabel = createTranslator({ locale: "en", messages: en });
    const persianLabel = createTranslator({ locale: "fa", messages: fa });
    expect(englishLabel("mentors.count", { n: 1 })).toBe("1 mentor");
    expect(englishLabel("mentors.count", { n: 0 })).toBe("0 mentors");
    expect(englishLabel("mentors.count", { n: 1270 })).toBe("1,270 mentors");
    expect(englishLabel("mentors.sessionsDone", { n: 1 })).toBe("1 session held");
    expect(englishLabel("mentors.years", { n: 1 })).toBe("1 year of experience");
    expect(englishLabel("mentors.yearsAtLeast", { n: 3 })).toBe("3 years or more");
    expect(englishLabel("common.minutes", { n: 1 })).toBe("1 minute");
    expect(persianLabel("mentors.count", { n: 1270 })).toBe("۱٬۲۷۰ منتور");
    expect(persianLabel("common.minutes", { n: 45 })).toBe("۴۵ دقیقه");
  });

  it("have the same keys in Persian and English", () => {
    expect(Object.keys(persian).sort()).toEqual(Object.keys(english).sort());
  });

  it("have no empty text", () => {
    expect(Object.entries({ ...english }).filter(([, text]) => text.trim() === "")).toEqual([]);
    expect(Object.entries({ ...persian }).filter(([, text]) => text.trim() === "")).toEqual([]);
  });

  it("tell a value from the text of a choice", () => {
    expect(placeholders("{kind, select, zoom {Zoom} other {{name} waits}} {count}")).toEqual(["count", "kind", "name"]);
  });

  it("use the same placeholders in both languages", () => {
    const wrong = Object.keys(english).filter((key) => placeholders(english[key]!).join() !== placeholders(persian[key]!).join());
    expect(wrong).toEqual([]);
  });

  it("write Persian with Persian letters (ی and ک), not the Arabic forms", () => {
    const arabic = Object.entries(persian).filter(([, text]) => /[يك]/.test(text));
    expect(arabic).toEqual([]);
  });

  it("never name a model", () => {
    const text = JSON.stringify([english, persian]).toLowerCase();
    for (const word of ["gpt", "claude", "gemini", "llama", "openai", "anthropic"]) expect(text).not.toContain(word);
  });
});
