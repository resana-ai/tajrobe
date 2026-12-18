"""Catch added or changed numeric claims and enforce the prompt's length limits."""

from prompts.tajrobe.evaluation import numbers, text


def check(case: dict, output: dict) -> bool:
    title, bio = output.get("suggested_headline"), output.get("suggested_bio")
    return (
        text(title) and len(title) <= 100
        and text(bio) and len(bio) <= 500
        and numbers(title + " " + bio) == {case["input"]["years_experience"]}
    )
