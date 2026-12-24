"""Prices of an agent are whole toman, and the person reads them in words before they agree."""

import pytest
from conftest import MARYAM, PAID
from tajrobe_api.mcp.money import in_words, parse
from test_agent_actions import AGENT
from test_mcp import call, gateway


@pytest.mark.parametrize(
    "said",
    [
        500_000,
        "500000",
        "۵۰۰۰۰۰",
        "۵۰۰٬۰۰۰ تومان",
        "٥٠٠ هزار تومان",
        "500 thousand toman",
        "۵۰۰۰۰۰۰ ریال",
    ],
)
def test_one_amount_however_it_is_written(said):
    assert parse(said) == 500_000


@pytest.mark.parametrize(
    ("said", "why"),
    [
        (500, "too little"),
        ("۲۵", "too little"),
        ("500 تا 700 هزار", "send one amount"),
        (True, "send one amount"),
        (25_000_000, "may be rials"),
        (5_000_000, "may be rials"),
        ("900 million toman", "too much"),
    ],
)
def test_what_cannot_be_meant_is_refused(said, why):
    with pytest.raises(ValueError, match=why):
        parse(said)


def test_words():
    assert parse(0) == 0 and "free" in in_words(0)
    assert in_words(1_500_000) == "۱ میلیون و ۵۰۰ هزار تومان (1 million 500 thousand toman)"


async def test_the_person_reads_the_price_in_words_and_a_part_asks_nobody(db, core):
    async with gateway() as rpc:
        change = {"offering_id": PAID, "price_toman": 600}
        assert "too little" in await call(rpc, "update_offering", change, who=MARYAM, **AGENT)
        assert "may be rials" in await call(
            rpc, "update_offering", {**change, "price_toman": 6_000_000}, who=MARYAM, **AGENT
        )
        assert core.sent("/approvals") == []
        change["price_toman"] = "۶۰۰ هزار تومان"
        asked = await call(rpc, "update_offering", change, who=MARYAM, **AGENT)
        assert asked["status"] == "pending_approval"
        assert asked["entered"] == {"price_toman": in_words(600_000)}
        assert in_words(600_000) in str(core.sent("/approvals")[-1])
        core.policy = "allow"
        done = await call(rpc, "update_offering", change, who=MARYAM, **AGENT)
        assert done["result"]["price_toman"] == 600_000
        wrong = {"offering_id": PAID, "price_irr": 6_000_000}
        assert "unknown_input" in await call(rpc, "update_offering", wrong, who=MARYAM, **AGENT)


async def test_a_budget_is_said_back(db):
    async with gateway() as rpc:
        found = await call(rpc, "find_mentors", {"max_price_toman": "۵ میلیون ریال"})
        assert found["entered"] == {"max_price_toman": in_words(500_000)}
        assert "too little" in await call(rpc, "find_mentors", {"max_price_toman": 25})
        tools = {t["name"]: t for t in (await rpc("tools/list", {}))["tools"]}
        for tool, field in (
            ("find_mentors", "max_price_toman"),
            ("match_mentors", "max_budget_toman"),
            ("create_offering", "price_toman"),
            ("create_group_session", "price_per_seat_toman"),
        ):
            assert "In TOMAN" in str(tools[tool]["inputSchema"]["properties"][field]), tool
