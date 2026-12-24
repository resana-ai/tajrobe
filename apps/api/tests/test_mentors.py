"""Becoming a mentor, working hours, work email, matching and the calendar feed."""

import re
import uuid

from conftest import (
    MARYAM,
    PAID,
    Api,
    book,
    mentee,
    mentor,
    rows,
    slots,
    stranger,
    visitor,
)
from sqlalchemy import text
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.services.dsr_service import DSRService

new = Api("usr_new")
PROFILE = {
    "display_name": "نگار",
    "headline": "مدیر محصول",
    "bio": "ده سال ساخت محصول در شرکت‌های بزرگ و کوچک",
    "company_name": "Example",
    "industry": "software",
    "years_experience": 10,
    "skills": ["محصول"],
    "timezone": "Asia/Tehran",
    "languages": ["fa"],
}


async def test_becoming_a_mentor(db):
    await new("GET", "/v1/mentors/me", expect=404)
    await new("POST", "/v1/mentors/me", PROFILE | {"timezone": "Mars/Base"}, 422)
    await new("POST", "/v1/mentors/me", PROFILE | {"sheba_payee_id": "IR00" + "1" * 22}, 422)
    made = await new("POST", "/v1/mentors/me", PROFILE, 201)
    offering = {
        "offering_type": "session_1on1",
        "title": "مرور مسیر شغلی",
        "description": "یک گفت‌وگوی چهل‌وپنج دقیقه‌ای دربارهٔ مسیر",
        "duration_minutes": 45,
        "price_toman": 300_000,
    }
    created = await new("POST", "/v1/offerings", offering, 201)
    await mentor("PUT", f"/v1/offerings/{created['id']}", {"title": "دزدی عنوان"}, 404)
    assert await slots(made["id"], 45) == []  # no hours yet means no times, never invented ones
    hours = {
        "rules": [
            {"day_of_week": d, "start_time_local": "10:00", "end_time_local": "12:00"}
            for d in range(7)
        ]
    }
    saved = await new("PUT", "/v1/mentors/me/availability", hours)
    assert saved["calendar_feed_url"].startswith("http")
    assert await slots(made["id"], 45)


async def test_archiving_an_offer_removes_it_from_both_current_catalogues(db):
    made = await new("POST", "/v1/mentors/me", PROFILE, 201)
    payload = {
        "offering_type": "short_question",
        "title": "پرسش کوتاه",
        "description": "پرسش کوتاه دربارهٔ مسیر شغلی",
    }
    offer = await new("POST", "/v1/offerings", payload, 201)
    other = await new("POST", "/v1/offerings", payload | {"title": "پرسش دوم"}, 201)
    assert len((await new("GET", "/v1/mentors/me"))["offerings"]) == 2
    await new("DELETE", f"/v1/offerings/{offer['id']}")
    for view in (
        await new("GET", "/v1/mentors/me"),
        await visitor("GET", f"/v1/mentors/{made['id']}"),
    ):
        assert [item["id"] for item in view["offerings"]] == [other["id"]]


async def test_work_email_needs_the_code_that_was_sent(db, core):
    await new("POST", "/v1/mentors/me", PROFILE, 201)
    ask = {"corporate_email": "negar@example-company.com"}
    asked = await new("POST", "/v1/mentors/me/verify-email", ask)
    assert not re.search(r"\d{6}", str(asked))
    code = re.search(r"\d{6}", core.sent("/messages")[0]["body"])[0]
    wrong = f"{(int(code) + 1) % 1_000_000:06d}"
    await new("POST", "/v1/mentors/me/confirm-email", ask | {"otp": wrong}, 400)
    done = await new("POST", "/v1/mentors/me/confirm-email", ask | {"otp": code})
    assert done["verified"] is True
    await new("POST", "/v1/mentors/me/confirm-email", ask | {"otp": code}, 400)
    stored = str((await db.execute(text("SELECT * FROM mentor_profiles"))).mappings().all())
    assert "negar@example" not in stored


async def test_five_wrong_codes_lock_it(db, core):
    await new("POST", "/v1/mentors/me", PROFILE, 201)
    ask = {"corporate_email": "negar@example-company.com"}
    await new("POST", "/v1/mentors/me/verify-email", ask)
    code = re.search(r"\d{6}", core.sent("/messages")[0]["body"])[0]
    wrong = f"{(int(code) + 1) % 1_000_000:06d}"
    for _ in range(5):
        await new("POST", "/v1/mentors/me/confirm-email", ask | {"otp": wrong}, 400)
    await new("POST", "/v1/mentors/me/confirm-email", ask | {"otp": code}, 429)


async def test_matching_gives_reasons_from_real_data(db, core):
    want = {"role_or_goal": "طراح سیستم‌های دیزاین", "max_budget_toman": 600_000}
    core.answer = "تجربهٔ مرتبط دارد."
    public = await visitor("POST", "/v1/mentors/guided-match", want)
    assert public["matches"]
    assert public["matches"][0]["explanation"] is None
    assert {r["code"] for r in public["matches"][0]["match_reasons"]} <= {
        "skill",
        "role",
        "verified",
        "rating",
        "budget",
        "next_time",
    }
    signed_in = await mentee("POST", "/v1/mentors/guided-match", want)
    assert signed_in["matches"][0]["explanation"] == "تجربهٔ مرتبط دارد."
    core.down = True
    assert (await mentee("POST", "/v1/mentors/guided-match", want))["matches"][0][
        "explanation"
    ] is None
    nothing = await visitor("POST", "/v1/mentors/guided-match", {"role_or_goal": "zzzzqqq"})
    assert nothing["matches"] == []


async def test_search_reads_persian_the_way_people_type_it(db):
    async def names(q):
        found = await visitor("GET", "/v1/mentors", params={"query": q})
        return [m["headline"] for m in found["items"]]

    assert len(await names("سیستم‌های")) == 2
    assert len(await names("سيستم های توزيع شده")) == 1  # Arabic letters, spaces for half-spaces
    assert len(await names("kubernetes معمار")) == 1
    assert await names("حسابداری") == []
    assert await names("!؟ ' \\ & |")  # strange signs are no error and hide nobody


async def test_search_covers_every_mentor_and_not_only_the_first_page(db):
    """120 more mentors: the one on the last page is found, counted, sorted and matched."""
    db.add_all(
        MentorProfile(
            user_id=f"usr_many_{n}",
            display_name=f"منتور {n}",
            headline="حسابدار ارشد" if n < 119 else "وكيل ماليات",
            bio="نمونه",
            industry="مالی",
            years_experience=n % 40,
            skills=["Excel"] if n < 119 else ["مالیات‌ستانی", "C"],
        )
        for n in range(120)
    )
    await db.commit()

    async def find(**params):
        return await visitor("GET", "/v1/mentors", params=params)

    for typed in ("وکیل مالیات", "ماليات", "مالیاتستانی", "منتور ۱۱۹", "منتور 119"):
        found = await find(query=typed)
        assert (found["total"], found["items"][0]["display_name"]) == (1, "منتور 119"), typed
    assert (await find(skill="c"))["total"] == 1
    page = await find(query="حسابدار", min_years=30, sort="experience", limit=10)
    assert page["total"] == len([n for n in range(119) if n % 40 >= 30])
    assert [m["years_experience"] for m in page["items"][:3]] == [39, 39, 38]
    seen, cursor = set(), None
    while cursor is not None or not seen:
        part = await find(query="حسابدار", limit=50, **({"cursor": cursor} if cursor else {}))
        seen |= {m["id"] for m in part["items"]}
        cursor = part["next_cursor"]
    assert len(seen) == part["total"] == 119
    assert (await find(verified=True))["total"] == 0
    want = {"role_or_goal": "کمک در مالیات", "skill": "C"}
    [match] = (await visitor("POST", "/v1/mentors/guided-match", want))["matches"]
    assert match["mentor"]["display_name"] == "منتور 119"
    prices = [m["starting_price_toman"] for m in (await find(sort="price", limit=100))["items"]]
    assert prices == sorted(prices)
    # what the plan uses, once there are many rows
    await db.execute(text("SET LOCAL enable_seqscan = off"))
    plan = "\n".join(
        await db.scalars(
            text(
                "EXPLAIN SELECT id FROM mentor_profiles "
                "WHERE array_to_tsvector(search_words) @@ to_tsquery('simple', 'وکیل')"
            )
        )
    )
    assert "ix_mentor_profiles_search" in plan


async def test_calendar_feed(db):
    booking = await book(PAID)
    from conftest import pay

    await pay(db, "session_bookings", booking["booking_id"], 500_000)
    url = (await mentor("GET", "/v1/mentors/me/availability"))["calendar_feed_url"]
    path = "/v1/" + url.split("/v1/", 1)[1]
    result = await visitor("GET", path)
    assert result.headers["cache-control"] == "private, no-store"
    feed = result.text
    assert booking["booking_id"] in feed.replace("\r\n ", "")
    assert "آماده‌شدن" not in feed.replace("\r\n ", "")
    assert "هدف جلسه" not in feed
    if booking.get("booking_code"):
        assert booking["booking_code"] not in feed
    await visitor("GET", path[:-3] + "abc", expect=403)
    assert MARYAM not in feed


async def test_favourites_belong_to_one_person_and_leave_with_them(db):
    id_ = (await visitor("GET", "/v1/mentors"))["items"][0]["id"]
    path = f"/v1/mentors/{id_}/favourite"
    await visitor("PUT", path, expect=401)
    await mentee("PUT", f"/v1/mentors/{uuid.uuid4()}/favourite", expect=404)
    assert await mentee("GET", "/v1/mentors/favourites") == {
        "items": [],
        "total": 0,
        "next_cursor": None,
    }
    for _ in range(2):  # twice is once
        assert await mentee("PUT", path) == {"favourite": True}
    await db.execute(text("UPDATE mentor_profiles SET vacation_mode = true"))
    await db.commit()
    kept = await mentee("GET", "/v1/mentors/favourites")
    assert (kept["total"], kept["items"][0]["id"]) == (1, id_)  # away, and still there
    assert (await stranger("GET", "/v1/mentors/favourites"))["total"] == 0
    data = await DSRService(db).export_user_data("usr_mentee")
    assert [row["mentor_id"] for row in data["favourite_mentors"]] == [id_]
    assert await mentee("DELETE", path) == {"favourite": False}
    assert (await mentee("GET", "/v1/mentors/favourites"))["total"] == 0
    await mentee("PUT", path)
    await DSRService(db).erase("usr_mentee")
    await db.commit()
    assert not await rows(db, "SELECT * FROM favourite_mentors")
