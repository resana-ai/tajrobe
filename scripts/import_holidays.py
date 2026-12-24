"""Validate a manually reviewed national calendar and stage it for a release.

Run in the product's API environment. No external URLs are fetched.
"""

import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

import jdatetime


def parts(day: date) -> tuple[int, int, int]:
    converted = jdatetime.date.fromgregorian(date=day)
    return converted.year, converted.month, converted.day


ROOT = Path(__file__).resolve().parents[1]
DESTINATIONS = (
    ROOT / "apps/web/src/lib/confirmed-holidays.json",
    ROOT / "apps/api/src/tajrobe_api/data/confirmed-holidays.json",
)
EDITORS = {"calendar.ut.ac.ir", "geophysics.ut.ac.ir", "ut.ac.ir", "farhang.gov.ir", "sccr.ir"}
FIXED = {"01-01", "01-02", "01-03", "01-04", "01-12", "01-13", "03-14", "03-15", "11-22", "12-29"}


def check_dates(document: dict) -> dict[str, str]:
    """Check the date pairs without producing an installable release."""
    year = document.get("year")
    if document.get("region") != "IR" or type(year) is not int or not 1400 <= year <= 1499:
        raise ValueError("Expected IR and a four-digit Solar Hijri year")
    days = document.get("days")
    total = document.get("confirmed_day_count")
    if not isinstance(days, list) or type(total) is not int or not len(days) == total > len(FIXED):
        raise ValueError("Count all distinct holidays, including those falling on Fridays")
    dates: dict[str, str] = {}
    labels = set()
    for item in days:
        if not isinstance(item, dict) or set(item) != {"date", "jalali", "title_fa"}:
            raise ValueError("Each date needs its Gregorian and Jalali forms and a title")
        iso = item["date"]
        if not isinstance(iso, str) or date.fromisoformat(iso).isoformat() != iso or iso in dates:
            raise ValueError("Invalid or duplicate ISO date")
        jy, jm, jd = parts(date.fromisoformat(iso))
        key = f"{jm:02}-{jd:02}"
        if jy != year or item["jalali"] != f"{year}-{key}":
            raise ValueError(f"Check both printed dates for {iso}")
        title = item["title_fa"]
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 250:
            raise ValueError("Expected a short nonempty holiday name")
        if not re.search(r"[\u0621-\u064a\u067e\u0686\u0698\u06a9\u06af\u06cc]", title):
            raise ValueError("Use a Persian holiday name")
        labels.add(key)
        dates[iso] = title.strip()
    if not FIXED.issubset(labels):
        raise ValueError(
            "Missing a fixed public holiday. Confirm the publication before proceeding"
        )
    return dict(sorted(dates.items()))


def reviewed(document: dict, source: bytes) -> dict:
    """A print date or a computed Hijri calendar cannot establish a day off."""
    year = document.get("year")
    if type(year) is not int or not 1400 <= year <= 1499:
        raise ValueError("Expected an explicit four-digit Solar Hijri year")
    if document.get("status") != "reviewed" or document.get("region") != "IR":
        raise ValueError("Only a reviewed IR calendar may be staged")
    reference = document.get("review_reference")
    if not isinstance(reference, str) or not re.fullmatch(
        r"[a-zA-Z0-9][a-zA-Z0-9_.-]{2,63}", reference
    ):
        raise ValueError("A non-personal approval record is required")
    url = document.get("source_url")
    parsed = urlsplit(url) if isinstance(url, str) else None
    if not (
        parsed
        and parsed.scheme == "https"
        and parsed.netloc in EDITORS
        and parsed.path.strip("/")
        and not parsed.query
        and not parsed.fragment
        and not any(c.isspace() for c in url)
    ):
        raise ValueError("Provide the exact public URL of the official calendar")
    digest = hashlib.sha256(source).hexdigest()
    if not source.startswith(b"%PDF-") or digest != document.get("source_sha256"):
        raise ValueError("The supplied publication differs from the reviewed PDF")
    dates = check_dates(document)
    return {
        "year": year,
        "review_reference": reference,
        "source_url": url,
        "source_sha256": digest,
        "confirmed_day_count": len(dates),
        "dates": dates,
    }


def update(
    entry: dict,
    *,
    write: bool,
    replace: str | None = None,
    destinations: tuple[Path, ...] = DESTINATIONS,
) -> None:
    previous = [json.loads(p.read_text()) if p.exists() else {} for p in destinations]
    if any(before != previous[0] for before in previous):
        raise ValueError("Restore the previous release first. The product copies differ")
    calendar = previous[0]
    key = str(entry["year"])
    old = calendar.get(key)
    if old and old != entry and old["source_sha256"] != replace:
        raise ValueError("To replace a release, pass its previous source SHA256 explicitly")
    if not write or old == entry:
        return
    calendar[key] = entry
    output = json.dumps(calendar, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    staged = []
    try:
        for dest in destinations:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=dest.parent, mode="w", delete=False) as temporary:
                temporary.write(output)
                staged.append((Path(temporary.name), dest))
        for temporary_path, dest in staged:
            temporary_path.chmod(0o644)
            temporary_path.replace(dest)
    finally:
        for temporary_path, _ in staged:
            temporary_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("publication", nargs="?", type=Path)
    parser.add_argument(
        "--check-dates", action="store_true", help="Preview date pairs only, without a release"
    )
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--replace", help="Previous SHA256 when intentionally replacing a year")
    args = parser.parse_args()
    try:
        if args.check_dates:
            if args.write or args.replace is not None or args.publication is not None:
                parser.error("Date preview cannot be combined with a PDF, --write or --replace")
            dates = check_dates(json.loads(args.review.read_text()))
            fridays = 0
            for iso, title in dates.items():
                day = date.fromisoformat(iso)
                year, month, number = parts(day)
                fridays += int(day.weekday() == 4)
                print(f"{year}-{month:02}-{number:02}  {iso}  {day:%a}  {title}")
            print(f"{len(dates)} dates, {fridays} Fridays. No release files changed.")
            return
        if args.publication is None:
            parser.error("A reviewed publication PDF is required")
        entry = reviewed(json.loads(args.review.read_text()), args.publication.read_bytes())
        update(entry, write=args.write, replace=args.replace)
    except (OSError, ValueError, AttributeError, KeyError, TypeError) as error:
        parser.error(str(error))
    print("Staged" if args.write else "Validated only", entry["year"], len(entry["dates"]), "days")


if __name__ == "__main__":
    main()
