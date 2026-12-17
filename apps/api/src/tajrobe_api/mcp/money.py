"""Prices as the assistant sends them: whole toman. Separ has the same reading of amounts (``mcp_money.py``).

An agent once sent 25 for «۲۵ میلیون تومان». An amount that cannot be meant is refused with what to send instead,
and what was understood is said back in words, on the card the person approves as well.
"""

import re
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BeforeValidator, WithJsonSchema

LEAST = 10_000  # toman; 0 is free
USUAL = 2_500_000  # more needs its unit in words, because it may be rials
MOST = 100_000_000

_DIGITS = {ord(d): str(i) for text in ("۰۱۲۳۴۵۶۷۸۹", "٠١٢٣٤٥٦٧٨٩") for i, d in enumerate(text)}
_SCALE = {
    "هزار": 10**3,
    "thousand": 10**3,
    "میلیون": 10**6,
    "million": 10**6,
    "میلیارد": 10**9,
    "billion": 10**9,
}
_TOMAN = {"تومان", "تومن", "toman", "tomans"}
_RIAL = {"ریال", "rial", "rials", "irr"}
_AMOUNT = re.compile(r"(\d+(?:\.\d+)?)\s*([^\W\d_]+(?: [^\W\d_]+)*)?")


def parse(value: Any) -> int:
    """Whole toman, or a ``ValueError`` that says what to send."""
    text = str(value).translate(_DIGITS).replace("\u200c", " ").replace("ي", "ی").replace("٫", ".")
    text = re.sub(r"(?<=\d)[٬،,](?=\d{3}(?!\d))", "", re.sub(r"\s+", " ", text).strip().lower())
    found = _AMOUNT.fullmatch(text)
    words = (found[2] or "").split() if found else []
    unit = words.pop() if words and words[-1] in _TOMAN | _RIAL else None
    if found is None or isinstance(value, bool) or any(word not in _SCALE for word in words):
        raise ValueError(
            "send one amount: digits in toman such as 500000, or digits with the unit such as "
            "«500 هزار تومان» or «5000000 ریال». For a range, ask the person which amount to use"
        )
    amount = Decimal(found[1])
    for word in words:
        amount *= _SCALE[word]
    if unit in _RIAL:
        amount /= 10
    if amount == 0:
        return 0
    if amount < LEAST:
        raise ValueError(
            f"{amount:,f} toman is too little for a session. Send the whole amount the person said: "
            "500 thousand toman is 500000 or «500 هزار تومان», not 500. Do not guess; ask them if it is not clear"
        )
    if amount > MOST:
        raise ValueError(
            f"{amount:,f} toman is too much for a session. Ask the person for the amount and its unit"
        )
    if amount > USUAL and unit is None:
        raise ValueError(
            f"{amount:,f} toman is unusually much for a session: it may be rials. Look at the person's own words, or "
            f"ask them, and send the amount again with its unit: «{amount:f} ریال» or «{amount:f} تومان»"
        )
    return round(amount)


Toman = Annotated[
    int,
    BeforeValidator(parse),
    WithJsonSchema(
        {
            "anyOf": [{"type": "integer"}, {"type": "string"}],
            "description": "In TOMAN, the whole amount: 500 thousand toman is 500000, not 500. Or the amount with "
            "the unit the person said, such as «500 هزار تومان» or «5000000 ریال»: Tajrobe converts it. 0 is free.",
        }
    ),
]


def in_words(toman: int) -> str:
    """«۱ میلیون و ۵۰۰ هزار تومان», and the same in English."""
    if toman == 0:
        return "رایگان (free)"
    parts, rest = [], toman
    for size, fa, en in ((10**6, "میلیون", "million"), (10**3, "هزار", "thousand"), (1, "", "")):
        if rest >= size:
            parts.append((rest // size, fa, en))
            rest %= size
    persian = " و ".join(f"{count} {fa}".strip() for count, fa, _ in parts)
    persian = persian.translate({ord(str(i)): d for i, d in enumerate("۰۱۲۳۴۵۶۷۸۹")})
    return f"{persian} تومان ({' '.join(f'{count} {en}'.strip() for count, _, en in parts)} toman)"


def entered(values: dict[str, Any]) -> dict[str, Any]:
    amounts = {k: in_words(v) for k, v in values.items() if k.endswith("_toman") and v is not None}
    if not amounts:
        return {}
    return {
        "entered": amounts,
        "how_to_tell": "Repeat the entered amount to the person in these words.",
    }
