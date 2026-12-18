"""Persian and technical terminology normalizer for Tajrobe mentor search."""

import re
import unicodedata
from typing import Any

from sqlalchemy import ColumnElement, Text, func

# Common Persian/Finglish mappings to English canonical tech terms
TECH_SYNONYMS = {
    "گولنگ": "go",
    "گو": "go",
    "پایتون": "python",
    "جاوااسکریپت": "javascript",
    "تایپ اسکریپت": "typescript",
    "فرانت اند": "frontend",
    "فرانت": "frontend",
    "بک اند": "backend",
    "بک": "backend",
    "داکر": "docker",
    "کوبرنتیز": "kubernetes",
    "کوبرنتیس": "kubernetes",
    "ری‌اکت": "react",
    "ریاکت": "react",
    "نکست": "nextjs",
    "نکست جی اس": "nextjs",
    "دولوپر": "developer",
    "معمار": "architect",
    "مدیر محصول": "product manager",
    "پروداکت": "product",
}


_LETTERS = str.maketrans(
    {
        **dict.fromkeys("يىئ", "ی"),
        **dict.fromkeys("آأإٱ", "ا"),
        **dict.fromkeys("ۀةۂ", "ه"),
        "ك": "ک",
        "ؤ": "و",
        "ـ": None,
        "\u200c": " ",  # half-space
        **dict.fromkeys("\u200d\u200e\u200f\u00ad"),
        **{d: str(i) for i, d in enumerate("۰۱۲۳۴۵۶۷۸۹")},
        **{d: str(i) for i, d in enumerate("٠١٢٣٤٥٦٧٨٩")},
    }
)
_MARKS = re.compile(r"[\u064b-\u065f\u0670]")
_LONGEST = 100  # letters of one word; a pasted address is no search word


def _plain(text: str) -> str:
    """One spelling for the ways people type the same letters."""
    folded = _MARKS.sub("", text).translate(_LETTERS)
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", folded)).strip().lower()


def plain(text: str) -> str:
    """``_plain`` for lists other than the mentors: no names of technologies are exchanged there."""
    return _plain(text)


def sql_spelling(column: Any) -> ColumnElement[str]:
    """The same spelling in PostgreSQL, with every space and half-space closed: a word typed with or without them
    is inside it."""
    kept = {chr(key): to for key, to in _LETTERS.items() if to and to != " "}
    gone = "".join(chr(key) for key, to in _LETTERS.items() if not to or to == " ")
    marks = "".join(map(chr, [*range(0x064B, 0x0660), 0x0670]))
    typed = "".join(kept) + gone + marks + " \t\r\n\u00a0"
    return func.lower(func.translate(column, typed, "".join(map(str, kept.values()))), type_=Text)


_CANONICAL = {_plain(known): term for known, term in TECH_SYNONYMS.items()}
_KNOWN = re.compile(
    rf"(?<!\w)({'|'.join(map(re.escape, sorted(_CANONICAL, key=len, reverse=True)))})(?!\w)"
)


def _split(text: str) -> list[str]:
    """``C`` and ``R`` are skills; one Persian letter, ``a`` and ``i`` are not words to look for."""
    words = (w[:_LONGEST] for w in re.split(r"[^\w+#]+", text) if w)
    return [w for w in words if len(w) > 1 or (w.isascii() and w.isalpha() and w not in "ai")]


def normalize_search_query(text: str) -> str:
    """One spelling, with the Persian name of a technology replaced by its usual one, as whole words only."""
    return _KNOWN.sub(lambda found: _CANONICAL[found[1]], _plain(text))


def words_of(text: str) -> list[str]:
    """The searchable words of a query or profile, spelled one way."""
    return _split(normalize_search_query(text))


def has_word(word: str, among: list[str]) -> bool:
    """Whole short words ("go"), or the start of longer ones ("طراح" finds "طراحی")."""
    return any(word == w or (len(word) > 2 and w.startswith(word)) for w in among)


def index_words(*texts: str) -> list[str]:
    """What a profile is found by: its words as typed, with half-spaces closed, and the usual technology names."""
    words: set[str] = set()
    for text in texts:
        words |= {
            *words_of(text),
            *_split(_plain(text)),
            *_split(_plain(text.replace("\u200c", ""))),
        }
    return sorted(words)


def search_expression(text: str, *, any_word: bool = False) -> str | None:
    """``text`` as a PostgreSQL tsquery with the rules of ``has_word``. ``None`` without a word to look for.

    The words hold letters, digits, ``_``, ``+`` and ``#`` only, so quoting them is enough.
    """

    def both(words: list[str]) -> str:
        return " & ".join(f"'{w}'" + (":*" if len(w) > 2 else "") for w in words)

    plain, parts, at = _plain(text[:300]), [], 0
    for known in _KNOWN.finditer(plain):
        parts += [both([w]) for w in _split(plain[at : known.start()])]
        meant = [both(w) for w in (_split(known[1]), _split(_CANONICAL[known[1]])) if w]
        parts.append(" | ".join(f"({m})" for m in meant))
        at = known.end()
    parts += [both([w]) for w in _split(plain[at:])]
    return (" | " if any_word else " & ").join(f"({p})" for p in parts) or None
