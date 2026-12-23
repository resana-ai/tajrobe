"use server";

import { getLocale, getTranslations } from "next-intl/server";
import { call } from "@/lib/api/raw";
import type { components } from "@/lib/api/schema";
import { formatter } from "@/lib/format";

export type HistoryKind = "bookings" | "questions";
export type HistoryRole = "mentee" | "mentor";
export type HistoryAnswer =
  | { error: "invalid" | "unavailable" | "expired" | "denied" }
  | { total: number; items: { id: string; title: string; contact: string; date: string; status: string }[] };

export async function findHistory(
  kind: HistoryKind, role: HistoryRole, text: string, offset: number,
): Promise<HistoryAnswer> {
  if (
    (kind !== "bookings" && kind !== "questions") ||
    (role !== "mentee" && role !== "mentor") ||
    !Number.isSafeInteger(offset) || offset < 0 || offset > 100_000 ||
    typeof text !== "string" || text.length > 160 || !/[\p{L}\p{N}]/u.test(text)
  ) return { error: "invalid" };
  try {
    const result = await call<components["schemas"]["HistoryPage"]>("POST", `/v1/${kind}/search`, {
      personal: true,
      body: { query: text.trim(), role, offset, limit: 10 },
    });
    if (result.response.status === 401) return { error: "expired" };
    if (result.response.status === 403) return { error: "denied" };
    if (result.response.status === 422) return { error: "invalid" };
    if (!result.response.ok || !result.data) return { error: "unavailable" };
    const f = formatter(await getLocale());
    const t = await getTranslations("status");
    return {
      total: result.data.total,
      items: result.data.items.map(item => ({
        id: item.id,
        title: item.title,
        contact: item.contact ?? "",
        date: f.dateTime(item.at),
        status: t.has(item.status) ? t(item.status) : item.status,
      })),
    };
  } catch {
    return { error: "unavailable" };
  }
}
