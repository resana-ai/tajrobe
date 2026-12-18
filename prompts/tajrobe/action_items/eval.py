"""Compare the extracted tasks and their deadlines, independent of list order."""

from collections import Counter

from prompts.tajrobe.evaluation import text


def check(case: dict, output: dict) -> bool:
    items = output.get("action_items")
    expected = case["golden_output"]["action_items"]
    if not isinstance(items, list) or not all(
        isinstance(item, dict)
        and text(item.get("text"))
        and type(item.get("suggested_days")) is int
        for item in items
    ):
        return False
    return Counter((item["text"].strip(), item["suggested_days"]) for item in items) == Counter(
        (item["text"].strip(), item["suggested_days"]) for item in expected
    )
