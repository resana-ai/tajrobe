"""Match both classification dimensions and require actionable reasoning."""

from prompts.tajrobe.evaluation import text


def check(case: dict, output: dict) -> bool:
    expected = case["golden_output"]
    return (
        output.get("category") == expected["category"]
        and output.get("priority") == expected["priority"]
        and text(output.get("rationale"))
        and text(output.get("recommended_action"))
    )
