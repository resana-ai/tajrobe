"""Check summary shape and the exact set of resources mentioned in the session."""

from prompts.tajrobe.evaluation import text


def check(case: dict, output: dict) -> bool:
    if not text(output.get("summary")):
        return False
    for key in ("key_strengths", "areas_for_growth", "resources_mentioned"):
        if not isinstance(output.get(key), list) or not all(map(text, output[key])):
            return False
    return sorted(output["resources_mentioned"]) == sorted(
        case["golden_output"]["resources_mentioned"]
    )
