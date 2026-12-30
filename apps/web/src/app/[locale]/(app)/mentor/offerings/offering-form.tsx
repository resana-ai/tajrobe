"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { Refine } from "@/components/refine";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AreaField, SelectField, TextField } from "@/components/form-field";
import type { components } from "@/lib/api/schema";
import { saveOffering } from "@/lib/mutations";

export function OfferingForm({ offering }: { offering?: components["schemas"]["OfferingItem"] }) {
  const t = useTranslations("offerings");
  const mentors = useTranslations("mentors");
  const mentor = useTranslations("mentor");
  const common = useTranslations("common");
  const [kind, setKind] = useState(offering?.offering_type ?? "session_1on1");
  const session = kind === "session_1on1";
  const lengths = [15, 30, 45, 60, 90];
  if (offering && !lengths.includes(offering.duration_minutes)) lengths.push(offering.duration_minutes);
  return (
    <ActionForm
      action={saveOffering}
      success={common("saved")}
      reset={!offering}
      onSuccess={offering ? undefined : () => setKind("session_1on1")}
      className="grid gap-4"
    >
      {offering ? (
        <input type="hidden" name="id" value={offering.id} />
      ) : (
        <SelectField
          name="offering_type"
          label={t("kind")}
          value={kind}
          onChange={(event) => setKind(event.target.value)}
          options={[
            { value: "session_1on1", label: mentor("session") },
            { value: "short_question", label: mentor("question") },
          ]}
        />
      )}
      <TextField name="title" placeholder={t("nameEx")} label={t("name")} defaultValue={offering?.title} required minLength={3} maxLength={150} />
      <AreaField name="description" placeholder={t("aboutEx")} label={t("about")} defaultValue={offering?.description} rows={3} required minLength={5} />
      <Refine target="description" surface="offering" field="Description of a mentoring session" />
      <div className="grid gap-4 sm:grid-cols-2">
        {/* Keep the draft through type switches. Disabled fields stay out of short-question submissions. */}
        <div hidden={!session}>
          <SelectField
            name="duration_minutes"
            disabled={!session}
            label={t("minutes")}
            defaultValue={String(offering?.duration_minutes ?? 45)}
            options={lengths.map((n) => ({ value: String(n), label: common("minutes", { n }) }))}
          />
        </div>
        <TextField name="price" field="price_toman" label={t("price")} hint={t("priceHint")} defaultValue={offering?.price_toman ?? 0} inputMode="numeric" required />
        <SelectField
          name="language"
          label={t("language")}
          defaultValue={offering?.language ?? "fa"}
          options={(["fa", "en", "both"] as const).map((value) => ({ value, label: mentors(value) }))}
        />
      </div>
      <div hidden={!session}>
        <AreaField name="intake_questions" label={t("intake")} disabled={!session} defaultValue={offering?.intake_questions?.join("\n")} rows={3} />
      </div>
      <SubmitButton className="justify-self-start">{offering ? common("save") : t("add")}</SubmitButton>
    </ActionForm>
  );
}
