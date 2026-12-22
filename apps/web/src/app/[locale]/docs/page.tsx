import GuideArt from "@/components/guide-art";
import { GuideBrowser } from "@/components/guide-browser";
import { setRequestLocale } from "next-intl/server";
import { PublicHeader } from "@/components/frame";

type Props = { params: Promise<{ locale: string }> };

export async function generateMetadata({ params }: Props) {
  return { title: (await params).locale === "fa" ? "راهنمای استفاده" : "Product guide" };
}

export default async function Docs({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const fa = locale === "fa";

  return (
    <div className="mx-auto max-w-7xl px-5 pb-20">
      <PublicHeader path="/docs" />
      <main id="main">
        <GuideBrowser
          title={fa ? "از سؤال تا قدم بعدی" : "From a question to a next step"}
          description={
            fa
              ? "پیدا کردن منتور، برگزاری جلسه و منتور شدن؛ قدم‌به‌قدم."
              : "Finding a mentor, holding a session and becoming a mentor, step by step."
          }
        />
        <GuideArt locale={fa ? "fa" : "en"} />
      </main>
    </div>
  );
}
