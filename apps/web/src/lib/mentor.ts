import "server-only";
import { redirect } from "next/navigation";
import { getLocale } from "next-intl/server";
import { getPathname } from "@/i18n/navigation";
import { api } from "./api/client";
import { optional } from "./api/server";

/** The person's own mentor profile, or null while they have none. */
export async function myProfile() {
  return optional(await (await api()).GET("/v1/mentors/me"));
}

/** Pages that only make sense with a profile send people to the form that creates one. */
export async function mentorOnly() {
  const profile = await myProfile();
  if (!profile) redirect(getPathname({ href: "/mentor", locale: await getLocale() }));
  return profile;
}
