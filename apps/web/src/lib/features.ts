import { CalendarClock, GraduationCap, Search, Users } from "lucide-react";

export function features(fa: boolean) {
  return [
    {
      href: "/mentors",
      Icon: Search,
      device: "people" as const,
      label: fa ? "پیدا کردن منتور" : "Find a mentor",
      instructions: fa
        ? "با موضوع، مهارت یا نام جست‌وجو کنید. در صفحهٔ منتور خدمت مناسب را انتخاب کنید تا زمان‌های آزاد را ببینید. زمان انتخابی ده دقیقه برایتان نگه داشته می‌شود."
        : "Search by topic, skill or name. On the mentor's page choose what you need to see the open times. The time you pick is kept for you for ten minutes.",
    },
    {
      href: "/sessions",
      Icon: CalendarClock,
      device: "calendar" as const,
      label: fa ? "جلسه‌های من" : "My sessions",
      instructions: fa
        ? "جلسه را باز کنید تا وارد شوید، زمان را جابه‌جا کنید یا آن را لغو کنید. بعد از جلسه یادداشت و قدم‌های بعدی همین‌جاست و می‌توانید نظر بدهید."
        : "Open a session to join it, move it or cancel it. Afterwards its notes and next steps are on the same page, and you can write a review.",
    },
    {
      href: "/office-hours",
      Icon: Users,
      device: "interview" as const,
      label: fa ? "جلسه‌های گروهی" : "Group sessions",
      instructions: fa
        ? "در جلسه‌ای که می‌خواهید ثبت‌نام کنید. سؤالتان را قبل از شروع به فهرست اضافه کنید. لینک ورود فقط برای کسانی است که ثبت‌نام کرده‌اند."
        : "Choose a session and take a seat. Add your question to the list before it starts. Only people with a seat get the meeting link.",
    },
    {
      href: "/mentor",
      Icon: GraduationCap,
      device: "identity" as const,
      label: fa ? "منتور شدن" : "Being a mentor",
      instructions: fa
        ? "پروفایل بسازید، خدمات و قیمت را اضافه کنید و ساعت‌های هفتگی را مشخص کنید. از آن پس در فهرست منتورها دیده می‌شوید."
        : "Create a profile, add what you offer with its price and set your weekly hours. From then on you appear in the list of mentors.",
    },
  ] as const;
}
