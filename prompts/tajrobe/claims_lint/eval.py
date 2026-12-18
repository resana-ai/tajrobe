"""Check the rules, quoted evidence and the clean negative case."""

from collections import Counter

from prompts.tajrobe.evaluation import text


def check(case: dict, output: dict) -> bool:
    items = output.get("violations")
    expected = case["golden_output"]["violations"]
    if not isinstance(items, list) or not all(
        isinstance(item, dict)
        and text(item.get("rule"))
        and text(item.get("span"))
        and item["span"] in case["input"]["text"]
        and text(item.get("explanation"))
        for item in items
    ):
        return False
    return Counter(item["rule"] for item in items) == Counter(item["rule"] for item in expected)
