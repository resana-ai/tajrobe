import { Badge, type BadgeTone } from "@resana/ui/badge";
import { useTranslations } from "next-intl";

const TONES: Record<string, BadgeTone> = {
  awaiting_payment: "warning",
  scheduled: "product",
  confirmed: "product",
  registered: "product",
  in_progress: "info",
  pending: "warning",
  pending_review: "warning",
  open: "warning",
  disputed: "warning",
  answered: "product",
  settled: "product",
  processed: "product",
};

/** A status as a badge with its Persian or English label; waiting is a warning, an ending is neutral. */
export function Status({ value }: { value: string }) {
  const t = useTranslations("status");
  return (
    <Badge tone={TONES[value] ?? "neutral"} dot>
      {t.has(value) ? t(value) : value}
    </Badge>
  );
}
