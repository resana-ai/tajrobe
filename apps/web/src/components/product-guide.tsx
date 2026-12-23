import { ArrowLeft, CalendarClock, NotebookPen, Plus, Search } from "lucide-react";
import { Link } from "@/i18n/navigation";

export function ProductGuide({ fa }: { fa: boolean }) {
  const steps = [
    {
      Icon: Search,
      title: fa ? "منتور را انتخاب کنید" : "Choose a mentor",
      description: fa
        ? "تجربه، قیمت، نظرها و نزدیک‌ترین زمان آزاد را ببینید. هدفتان را هم می‌توانید بنویسید تا پیشنهاد بگیرید."
        : "See experience, price, reviews and the next open time. You can also write your goal and get suggestions.",
    },
    {
      Icon: CalendarClock,
      title: fa ? "زمان را نگه دارید" : "Keep a time",
      description: fa
        ? "زمان انتخابی ده دقیقه برای شماست. بنویسید از جلسه چه می‌خواهید و اگر هزینه دارد در رسانا پرداخت کنید."
        : "The time is yours for ten minutes. Write what you want from the session and, if it has a price, pay in Resana.",
    },
    {
      Icon: NotebookPen,
      title: fa ? "با قدم‌های روشن برگردید" : "Leave with next steps",
      description: fa
        ? "از صفحهٔ جلسه وارد شوید. منتور بعد از آن یادداشت و قدم‌های بعدی را می‌نویسد."
        : "Join from the session's page. The mentor then writes notes and next steps.",
    },
  ];
  return (
    <section className="product-guide" aria-labelledby="guide-title">
      <div>
        <h2 id="guide-title">{fa ? "از سؤال تا قدم بعدی" : "From a question to a next step"}</h2>
        <p>
          {fa
            ? "با حساب رسانا وارد شوید. جست‌وجوی منتور و دیدن زمان‌ها به ورود نیاز ندارد."
            : "Sign in with Resana. Searching and seeing open times needs no account."}
        </p>
        <Link href="/mentors">
          {fa ? "دیدن منتورها" : "See the mentors"}
          <ArrowLeft aria-hidden className="size-5 ltr:rotate-180" />
        </Link>
      </div>
      <div>
        {steps.map(({ Icon, title, description }, index) => (
          <details key={title} open={index === 0}>
            <summary>
              <Icon aria-hidden />
              {title}
              <Plus aria-hidden />
            </summary>
            <p>{description}</p>
          </details>
        ))}
      </div>
    </section>
  );
}
