"""Tests of the benchmark harness. Deliberately separate from a live model score."""

import json

import pytest
from tajrobe_api import ai

from prompts.tajrobe import evaluation
from prompts.tajrobe.match_explain.eval import check as reason_matches
from prompts.tajrobe.report_triage.eval import check as triage_matches
from prompts.tajrobe.transcript_cleanup.eval import check as transcript_matches


@pytest.mark.parametrize("task", evaluation.TASKS)
async def test_each_case_requires_a_reply_and_invalid_replies_fail(monkeypatch, task):
    calls = []

    async def invalid(route, system, user, *, json_mode):
        assert route == "fast" and json_mode == (task != "match_explain")
        assert "{{" not in user + system and "golden_output" not in user + system
        assert len(system) > 30 and len(user) > 30
        calls.append(user)
        return "malformed"

    monkeypatch.setattr(ai, "chat", invalid)
    result = await evaluation.evaluate(task)
    assert len(set(calls)) == result["cases"] == len(result["failed_case_ids"])
    assert result["passed"] == 0


async def test_outage_never_yields_a_score(monkeypatch):
    async def offline(*args, **kwargs):
        raise ai.AIUnavailable

    monkeypatch.setattr(ai, "chat", offline)
    with pytest.raises(ai.AIUnavailable):
        await evaluation.evaluate("match_explain")


async def test_one_valid_reply_among_wrong_answers_is_counted_once(monkeypatch):
    async def answers(*args, **kwargs):
        return json.dumps({
            "category": "harassment",
            "priority": "critical",
            "rationale": "threat",
            "recommended_action": "human review",
        })

    monkeypatch.setattr(ai, "chat", answers)
    result = await evaluation.evaluate("report_triage")
    assert result["passed"] == 1 and "rep_002" not in result["failed_case_ids"]


def test_same_length_replacements_reordering_and_extra_claims_fail():
    case = {"input": {"raw_transcript": "من میخواهم شروع کنم"}}
    assert transcript_matches(case, {"cleaned_text": "من می‌خواهم شروع کنم."})
    assert not transcript_matches(case, {"cleaned_text": "من میخواهم شروع نشود."})
    assert not transcript_matches(case, {"cleaned_text": "شروع من میخواهم کنم."})
    match = evaluation.cases("match_explain")[0]
    assert reason_matches(match, "۹ سال تجربه Go")
    assert not reason_matches(match, "۹ سال تجربه Go و ۵۰ پروژه")
    assert not triage_matches(evaluation.cases("report_triage")[0], {"priority": "high"})
