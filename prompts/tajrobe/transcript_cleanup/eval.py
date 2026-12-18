"""A reordered or substituted token must fail even if the count is unchanged."""

import re

from prompts.tajrobe.evaluation import text


def tokens(value: str) -> list[str]:
    return re.findall(r"\w+", re.sub(r"[\u064B-\u065F\u0670\u200c]", "", value))


def check(case: dict, output: dict) -> bool:
    cleaned = output.get("cleaned_text")
    return text(cleaned) and tokens(cleaned) == tokens(case["input"]["raw_transcript"])
