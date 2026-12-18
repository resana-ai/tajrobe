"""Check markers from the benchmark, including Persian, Arabic and Latin digits."""

from prompts.tajrobe.evaluation import numbers


def check(case: dict, output: str) -> bool:
    mentioned = numbers(output)
    allowed = {case["input"]["years_experience"], case["input"]["total_sessions"]}
    return mentioned <= allowed and all(
        int(word) in mentioned if word.isdecimal() else word.casefold() in output.casefold()
        for word in case["expected_contains"]
    )
