"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { TextField } from "@/components/form-field";
import { confirmWorkCode, sendWorkCode } from "@/lib/mutations";

export function WorkEmail() {
  const t = useTranslations("profile");
  const common = useTranslations("common");
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  if (!sent) {
    return (
      <ActionForm action={sendWorkCode} onSuccess={() => setSent(true)} className="grid gap-3">
        <TextField name="corporate_email" type="email" label={t("email")} value={email} onChange={(event) => setEmail(event.target.value)} required />
        <SubmitButton variant="outline" className="justify-self-start">
          {t("sendCode")}
        </SubmitButton>
      </ActionForm>
    );
  }
  return (
    <ActionForm action={confirmWorkCode} success={common("saved")} className="grid gap-3">
      <p role="status" className="text-sm text-muted">
        {t("codeSent", { email })}
      </p>
      <input type="hidden" name="corporate_email" value={email} />
      <TextField name="otp" label={t("code")} inputMode="numeric" autoComplete="one-time-code" ltr required minLength={4} maxLength={10} />
      <div className="flex gap-2">
        <SubmitButton>{t("confirm")}</SubmitButton>
      </div>
    </ActionForm>
  );
}
