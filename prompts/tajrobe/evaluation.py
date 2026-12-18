"""Run the Tajrobe benchmarks through Core. Only input fields cross the model boundary."""

import argparse
import asyncio
import importlib
import json
import re
from pathlib import Path

from tajrobe_api import ai

ROOT = Path(__file__).parent
TASKS = tuple(sorted(path.parent.name for path in ROOT.glob("*/eval.py")))


def cases(task: str) -> list[dict]:
    if task not in TASKS:
        raise ValueError("Unknown benchmark")
    rows = [
        json.loads(line)
        for line in (ROOT / task / "golden.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    ids = [row.get("case_id") or row["id"] for row in rows]
    if not ids or len(set(ids)) != len(rows):
        raise ValueError("Expected at least one case with a unique ID per row")
    return rows


def messages(task: str, fields: dict) -> tuple[str, str]:
    template = (ROOT / task / "prompt.md").read_text(encoding="utf-8")
    system, inputs, output = re.split(
        r"(?m)^## (?=ورودی|(?:ساختار )?خروجی)", template.split("# System Prompt\n", 1)[1]
    )

    def render(match: re.Match[str]) -> str:
        value = fields[match[1]]
        return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)

    # Keep user data outside the system instructions. Substitute once, even for braces in data.
    return system.strip() + "\n\n## " + output.strip(), re.sub(r"{{(\w+)}}", render, inputs.strip())


def text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def numbers(value: str) -> set[int]:
    return {int(number) for number in re.findall(r"\d+", value)}


async def evaluate(task: str) -> dict:
    rows = cases(task)
    check = importlib.import_module(f"prompts.tajrobe.{task}.eval").check
    failed = []
    for case in rows:
        system, user = messages(task, case["input"])
        structured = task != "match_explain"
        reply = await ai.chat("fast", system, user, json_mode=structured)
        try:
            output = json.loads(reply) if structured else reply
        except json.JSONDecodeError:
            output = None
        valid = isinstance(output, dict if structured else str)
        if not valid or not check(case, output):
            failed.append(case.get("case_id") or case["id"])
    return {
        "task": task,
        "route": "fast",
        "cases": len(rows),
        "failed_case_ids": failed,
        "passed": len(rows) - len(failed),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=TASKS)
    args = parser.parse_args()
    try:
        result = asyncio.run(evaluate(args.task))
    except ai.AIUnavailable:
        raise SystemExit("Core could not complete the run. No score is available.") from None
    print(json.dumps(result))
    raise SystemExit(int(bool(result["failed_case_ids"])))


if __name__ == "__main__":
    main()
