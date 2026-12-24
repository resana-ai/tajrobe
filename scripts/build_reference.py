"""Write apps/api/openapi.json and the data of the web app's reference pages: catalog.js and feature-chapters.ts.

    uv run python scripts/build_reference.py

Reads scripts/guides.json (four texts per language: title, before you start, steps, result), the product
manifest, and the API as the code defines it. The viewer beside catalog.js is the same in every Resana product.
"""

import json
import re
from pathlib import Path

import yaml
from tajrobe_api.main import app

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "apps/web"
PUBLIC = ("id", "name", "summary", "scopes", "roles", "events", "tools", "webhook_events")
WORKFLOWS = [
    {
        "id": "career_plan",
        "agent": "resana.talent_copilot",
        "model": False,
        "guidance": True,
        "title": {"en": "Review my plan and find a mentor", "fa": "مرور برنامه و پیدا کردن منتور"},
        "inputs": ["job"],
        "steps": ["masir.get_next_steps", "tajrobe.find_mentors"],
    },
    {
        "id": "tajrobe_choose_mentor",
        "agent": "resana.talent_copilot",
        "model": False,
        "guidance": False,
        "title": {"en": "Find a mentor and book a session", "fa": "یافتن منتور و رزرو جلسه"},
        "inputs": ["topic"],
        "steps": ["tajrobe.find_mentors"],
    },
    {
        "id": "tajrobe_open_times",
        "agent": "resana.talent_copilot",
        "model": False,
        "guidance": False,
        "title": {"en": "Choose an open time", "fa": "انتخاب وقت خالی"},
        "inputs": ["from_run", "offering_id"],
        "steps": ["tajrobe.get_mentor_slots"],
    },
    {
        "id": "tajrobe_request_session",
        "agent": "resana.talent_copilot",
        "model": False,
        "guidance": False,
        "title": {"en": "Review a mentor session", "fa": "بررسی جلسهٔ منتوری"},
        "inputs": ["from_run", "offering_id", "start", "goal"],
        "steps": ["tajrobe.book_session"],
    },
    {
        "id": "tajrobe_find_session",
        "agent": "resana.talent_copilot",
        "model": False,
        "guidance": False,
        "title": {"en": "Find a mentor session by code", "fa": "یافتن جلسهٔ منتوری با کد رزرو"},
        "inputs": ["code"],
        "steps": ["tajrobe.search_records"],
    },
    {
        "id": "tajrobe_sessions",
        "agent": "resana.talent_copilot",
        "model": False,
        "guidance": True,
        "title": {"en": "Check my mentor sessions", "fa": "مرور جلسه‌های منتوری من"},
        "inputs": [],
        "steps": ["tajrobe.list_my_sessions"],
    },
]


def main() -> None:
    guides = json.loads((ROOT / "scripts/guides.json").read_text(encoding="utf-8"))
    slugs = [guide["id"] for guide in guides]
    if len(set(slugs)) != len(slugs) or not all(re.fullmatch(r"[a-z0-9-]+", slug) for slug in slugs):
        raise SystemExit("guide ids must be unique and use a-z, 0-9 and hyphens")
    for guide in guides:
        if any(len(guide[lang]) != 4 or not all(guide[lang]) for lang in ("en", "fa")):
            raise SystemExit(f"{guide['id']}: four texts are needed in each language")
    source = yaml.safe_load((ROOT / "deploy/resana/product.yaml").read_text(encoding="utf-8"))
    meta = {field: source[field] for field in PUBLIC if field in source} | {"workflows": WORKFLOWS, "handbook": guides}
    doc = app.openapi()
    (ROOT / "apps/api/openapi.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    doc.pop("servers", None)
    spec = json.dumps({"meta": meta, "doc": doc}, ensure_ascii=False, separators=(",", ":"))
    (WEB / "public/reference/catalog.js").write_text(f"window.ResanaReference({spec});\n", encoding="utf-8")
    chapters = [{"id": g["id"], "en": g["en"][0], "fa": g["fa"][0]} for g in guides]
    (WEB / "src/components/feature-chapters.ts").write_text(
        "// Written by scripts/build_reference.py from scripts/guides.json.\n"
        f"export const chapters = {json.dumps(chapters, ensure_ascii=False, indent=2)} as const;\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
