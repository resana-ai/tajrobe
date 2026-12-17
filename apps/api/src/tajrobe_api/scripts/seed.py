"""Sample mentors for development and tests: ``python -m tajrobe_api.scripts.seed``.

They are made up, so they carry no rating, no sessions and no confirmed work email.
"""

import asyncio
import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from tajrobe_api.config import settings
from tajrobe_api.database import async_session_factory
from tajrobe_api.models.availability import AvailabilityRule
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering

SEED_MENTORS: list[dict[str, Any]] = [
    {
        "id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
        "user_id": "usr_maryam_berlin_01",
        "display_name": "مریم محمدی",
        "headline": "معمار ارشد سیستم‌های توزیع‌شده و میکروسرویس‌ها",
        "bio": "بیش از ۱۰ سال تجربه در طراحی و مقیاس‌پذیری زیرساخت‌های پرترافیک ابری در برلین و تهران. متخصص زبان Go و پایگاه‌داده‌های توزیع‌شده.",
        "years_experience": 10,
        "industry": "Cloud Infrastructure & Distributed Systems",
        "company_display_mode": "named",
        "company_name": "Resana Cloud Services",
        "timezone": "Europe/Berlin",
        "skills": ["Go", "Distributed Systems", "Kubernetes", "PostgreSQL", "Kafka"],
        "offerings": [
            {
                "id": uuid.UUID("11111111-1111-1111-1111-111111111112"),
                "offering_type": "session_1on1",
                "title": "مشاوره معماری و کدریویو پروژه‌های پرترافیک",
                "description": "بررسی فنی معماری، بهینه‌سازی کوئری‌های دیتابیس و طراحی مایکروسرویس‌های پایدار.",
                "duration_minutes": 60,
                "price_toman": 500000,
                "is_free": False,
                "language": "both",
                "intake_questions": [
                    "چالش اصلی معماری شما چیست؟",
                    "لینک ریپازیتوری یا داکیومنت طرح معماری",
                ],
            },
            {
                "id": uuid.UUID("11111111-1111-1111-1111-111111111113"),
                "offering_type": "session_1on1",
                "title": "جلسه معارفه و بررسی نقشه راه شغلی (رایگان)",
                "description": "۱۵ دقیقه گفتگوی اولیه پیرامون مهاجرت کاری به اروپا و مسیر یادگیری تخصص سیستم‌های توزیع‌شده.",
                "duration_minutes": 15,
                "price_toman": 0,
                "is_free": True,
                "language": "fa",
                "intake_questions": ["هدف شما از ورود به حوزه سیستم‌های توزیع‌شده چیست؟"],
            },
        ],
    },
    {
        "id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
        "user_id": "usr_reza_tehran_02",
        "display_name": "رضا احمدی",
        "headline": "مدیر فنی هوش مصنوعی و راهکارهای LLMOps",
        "bio": "هدایت تیم‌های هوش مصنوعی و پیاده‌سازی زیرساخت‌های استقرار مدل‌های زبانی بزرگ، ارزیابی مدل و RAG سازمانی.",
        "years_experience": 8,
        "industry": "Artificial Intelligence & LLMOps",
        "company_display_mode": "named",
        "company_name": "Resana AI Labs",
        "timezone": "Asia/Tehran",
        "skills": ["Python", "LLMOps", "FastAPI", "Vector DBs", "RAG"],
        "offerings": [
            {
                "id": uuid.UUID("22222222-2222-2222-2222-222222222223"),
                "offering_type": "session_1on1",
                "title": "مشاوره راهبری فنی و پیاده‌سازی سیستم‌های RAG",
                "description": "بررسی معماری چت‌بات‌های شرکتی، تکنیک‌های بهینه‌سازی Prompt و Chunking اطلاعات.",
                "duration_minutes": 45,
                "price_toman": 450000,
                "is_free": False,
                "language": "fa",
                "intake_questions": ["توضیح کوتاه ساختار داده‌ها و حجم متون آموزشی"],
            },
        ],
    },
    {
        "id": uuid.UUID("33333333-3333-3333-3333-333333333333"),
        "user_id": "usr_sara_tehran_03",
        "display_name": "سارا راد",
        "headline": "طراح ارشد سیستم‌های دیزاین و دسترس‌پذیری وب",
        "bio": "متخصص دیزاین سیستم‌های چندمحصولی، دسترس‌پذیری WCAG و تعامل انسان و کامپیوتر در سرویس‌های مالی.",
        "years_experience": 6,
        "industry": "Product Design & UX",
        "company_display_mode": "industry_only",
        "company_name": None,
        "timezone": "Asia/Tehran",
        "skills": ["Design Systems", "UI/UX", "Accessibility", "Figma"],
        "offerings": [
            {
                "id": uuid.UUID("33333333-3333-3333-3333-333333333334"),
                "offering_type": "session_1on1",
                "title": "بررسی پورتفولیو و ممیزی سیستم دیزاین",
                "description": "بررسی موشکافانه نمونه‌کارها، رعایت استانداردهای دسترس‌پذیری و بازخورد اختصاصی.",
                "duration_minutes": 45,
                "price_toman": 300000,
                "is_free": False,
                "language": "fa",
                "intake_questions": ["لینک پورتفولیو یا فایل فیگما"],
            },
            {
                "id": uuid.UUID("33333333-3333-3333-3333-333333333335"),
                "offering_type": "short_question",
                "title": "یک پرسش کوتاه دربارهٔ طراحی محصول",
                "description": "پرسش خود را بنویسید یا ضبط کنید؛ تا ۷۲ ساعت پاسخ می‌گیرید.",
                "duration_minutes": 15,
                "price_toman": 0,
                "is_free": True,
                "language": "fa",
                "intake_questions": [],
            },
        ],
    },
]


# Saturday to Wednesday, 10:00 to 18:00 in the mentor's own time zone
SEED_HOURS = [(day, "10:00", "18:00") for day in range(5)]


async def seed_database(
    factory: async_sessionmaker[AsyncSession] = async_session_factory,
) -> None:
    """Add the sample mentors that are missing. Run it by hand, and never in production."""
    if settings.environment == "production":
        raise SystemExit("Sample mentors are not for production")
    async with factory() as session, session.begin():
        for sample in SEED_MENTORS:
            if await session.get(MentorProfile, sample["id"]):
                continue
            session.add(MentorProfile(**{k: v for k, v in sample.items() if k != "offerings"}))
            await session.flush()
            for offering in sample["offerings"]:
                session.add(Offering(mentor_id=sample["id"], **offering))
            for day, start, end in SEED_HOURS:
                session.add(
                    AvailabilityRule(
                        mentor_id=sample["id"],
                        day_of_week=day,
                        start_time_local=start,
                        end_time_local=end,
                        buffer_minutes=15,
                        daily_max_sessions=6,
                    )
                )


if __name__ == "__main__":
    asyncio.run(seed_database())
