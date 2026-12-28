# Iranian holiday calendars

Tajrobe checks the reviewed calendar for the mentor's local date before offering a regular slot. An explicit availability exception takes priority. The scheduling service runs without an annual publication. In that case it keeps the fixed Solar Hijri dates and, for 1405 only, an older set of lunar dates. Neither source constitutes a reviewed annual release. The absence of a marker does not establish a working day.

**1406 remains unverified.** A mentor may block individual dates under Days off. Both the mentor and the learner see a notice when a year has no reviewed calendar. Owners should review 1406 before people start scheduling across Nowruz, up to 60 days in advance.

## 1406 reviewer worksheet

The [27 proposed holidays](../reference/holidays-IR-1406.candidate.json) are a draft. Four fall on Fridays. The [University of Tehran publication](<https://calendar.ut.ac.ir/documents/2139738/7092644/Calendar-1406-Edited.pdf/5544e23e-f7e7-50f7-4cbf-48ece1c607a2?t=1794908705458>) identifies the edition. Two separate readings of the [published copy](<https://kargozin.com/wp-content/uploads/2026/11/تقویم-رسمی-سال-1406-هجری-شمسی.pdf>) agree on the marked days, including 9 Esfand, the second day of Eid al-Fitr. The copy has a different page count from the university link. It cannot authenticate a release.

```sh
python scripts/import_holidays.py docs/reference/holidays-IR-1406.candidate.json --check-dates
```

The preview prints both calendars, the weekday, name and total. It accepts no publication file or write flags. To prepare a review, copy the JSON to `review.json` and compare each day against the official PDF. Check the unmarked months as well. After reviewing, record the original PDF’s SHA256 in `source_sha256`, set `review_reference` to the approval record and change `status` to `reviewed`. Use the validation step below before any write. The draft stays outside the runtime data and cannot be installed as it stands.

<details>
<summary>تطبیق با تقویم رسمی ۱۴۰۶</summary>

<p dir="rtl" lang="fa">فهرست پیشنهادی ۲۷ روز دارد. چهار روز آن جمعه است. تاریخ‌های ۱۳ فروردین، ۱۴ خرداد، ۲۹ مرداد و ۲۲ بهمن را از شمارش حذف نکنید. نهم اسفند هم به مناسبت عید فطر تعطیل است. پیش از انتشار، تاریخ‌ها را با نسخهٔ رسمی تطبیق دهید و شناسهٔ تأیید و اثر انگشت فایل را ثبت کنید. اجرای دستور پیش‌نمایش، تقویم محصول را تغییر نمی‌دهد.</p>

</details>

## Stage and verify the release

Use the [Calendar Center of the University of Tehran](https://calendar.ut.ac.ir/). A mirror, calculated date or generic observance list alone cannot confirm a closure. Keep the original PDF and the reviewing team's approval record. The product never downloads them at runtime.

The same reviewed JSON and PDF work independently in Separ and Tajrobe. The JSON needs these fields.

| Field | Meaning |
| --- | --- |
| `region`, `year`, `status` | `IR`, the integer Solar Hijri year and `reviewed` |
| `source_url`, `source_sha256` | Official public URL and lowercase SHA256 of the reviewed PDF |
| `review_reference` | Non-personal reference to the approval record. It goes into the public bundle. |
| `confirmed_day_count` | Distinct holidays counted directly on the printed calendar, including Fridays |
| `days` | An array of objects, each with Gregorian `date`, printed Solar Hijri `jalali`, both as zero-padded `YYYY-MM-DD`, and Persian `title_fa`. Combine simultaneous holidays into a single title. |

Run the following from this repository with the API environment activated. Start with the preview. Compare the reported year and count to the publication. Only add `--write` when satisfied.

```sh
python scripts/import_holidays.py review.json official.pdf
python scripts/import_holidays.py review.json official.pdf --write
pytest -q apps/api/tests/test_holiday_import.py apps/api/tests/unit/test_holiday_calendar.py
```

The import verifies the digest against the file, the two forms of each date, counts, duplicates and the fixed holiday set. It cannot verify that the supplied document is genuine or that the reviewer copied every printed holiday. Inspect both generated `confirmed-holidays.json` files, run the web calendar tests and release the web and API together. Each old year is retained. Corrections need `--replace` with the previous publication digest. To roll back, restore the previous release's files and rebuild.
