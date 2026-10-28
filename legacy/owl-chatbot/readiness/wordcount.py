"""
Word count is calculated here in Python, never by the model.

The counting convention is the one used by the handoff experiment.
A limit is judged only when the instructions/rubric state one that can be
interpreted without guessing; otherwise the check is "Needs review".
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .genai import handoff

count_words = handoff.count_words
CONVENTION = handoff.WORD_COUNT_CONVENTION

_NUM = r"(\d{1,3}(?:,\d{3})+|\d+)"
_RANGE = re.compile(
    r"(?:between\s+)?" + _NUM + r"\s*(?:-|–|—|to|and)\s*" + _NUM + r"\s*(?:-\s*)?words?\b", re.I
)
_MAX = re.compile(
    r"\b(?:no\s+more\s+than|not\s+(?:to\s+)?exceed(?:ing)?|at\s+most|maximum(?:\s+of)?|max\.?|"
    r"up\s+to|fewer\s+than|less\s+than|under|limit(?:ed)?\s+(?:of|to))\s+" + _NUM + r"\s*(?:-\s*)?words?\b",
    re.I,
)
_MAX_AFTER = re.compile(_NUM + r"\s*(?:-\s*)?words?\s+(?:or\s+(?:fewer|less)|maximum|max\b|at\s+most)", re.I)
_MIN = re.compile(
    r"\b(?:at\s+least|no\s+(?:fewer|less)\s+than|minimum(?:\s+of)?|min\.?|more\s+than)\s+" + _NUM + r"\s*(?:-\s*)?words?\b",
    re.I,
)
_MIN_AFTER = re.compile(_NUM + r"\s*(?:-\s*)?words?\s+(?:or\s+more|minimum|min\b|at\s+least)", re.I)
# vague length wording or a number of words with no direction
_VAGUE = re.compile(
    r"\b(?:about|around|approximately|roughly|~)\s*" + _NUM + r"\s*(?:-\s*)?words?\b|" + _NUM + r"\s*(?:-\s*)?words?\b|"
    r"\bword\s+(?:count|limit)\b",
    re.I,
)


@dataclass
class Limit:
    status: str                      # "none" | "clear" | "unclear"
    minimum: int | None = None
    maximum: int | None = None
    source: str = ""                 # "instructions" | "rubric"
    evidence: str = ""               # exact text from that source
    note: str = ""
    mentions: list[str] = field(default_factory=list)


def _n(s: str) -> int:
    return int(s.replace(",", ""))


def _sentence(text: str, start: int, end: int) -> str:
    left = max(text.rfind(c, 0, start) for c in ".\n!?") + 1
    rights = [i for i in (text.find(c, end) for c in ".\n!?") if i != -1]
    right = min(rights) + 1 if rights else len(text)
    return text[left:right].strip()


def find_limits(text: str) -> list[tuple[int | None, int | None, str, bool]]:
    """(min, max, exact sentence, clear?) for every word-length statement in text."""
    found, used = [], []

    def take(m, lo, hi, clear=True):
        if any(m.start() < b and a < m.end() for a, b in used):
            return
        used.append((m.start(), m.end()))
        found.append((lo, hi, _sentence(text, m.start(), m.end()), clear))

    for m in _RANGE.finditer(text):
        lo, hi = sorted((_n(m.group(1)), _n(m.group(2))))
        take(m, lo, hi)
    # strict wording ("fewer than 150", "more than 150") excludes the number itself
    for m in list(_MAX.finditer(text)) + list(_MAX_AFTER.finditer(text)):
        strict = bool(re.match(r"(fewer|less)\s+than|under", m.group(0), re.I))
        take(m, None, _n(m.group(1)) - strict)
    for m in list(_MIN.finditer(text)) + list(_MIN_AFTER.finditer(text)):
        strict = bool(re.match(r"more\s+than", m.group(0), re.I))
        take(m, _n(m.group(1)) + strict, None)
    for m in _VAGUE.finditer(text):
        take(m, None, None, clear=False)
    return found


def resolve_limit(instructions: str, rubric: str = "") -> Limit:
    stated = [(lo, hi, ev, ok, "instructions") for lo, hi, ev, ok in find_limits(instructions)]
    stated += [(lo, hi, ev, ok, "rubric") for lo, hi, ev, ok in find_limits(rubric or "")]
    if not stated:
        return Limit("none", note="No word limit is stated, so length is not judged.")
    first = stated[0]
    mentions = [s[2] for s in stated]
    if any(not s[3] for s in stated):
        vague = next(s for s in stated if not s[3])
        return Limit("unclear", source=vague[4], evidence=vague[2], mentions=mentions,
                     note="Length is mentioned but no clear minimum or maximum could be read from it.")
    lo = max((s[0] for s in stated if s[0] is not None), default=None)
    hi = min((s[1] for s in stated if s[1] is not None), default=None)
    bounds = {(s[0], s[1]) for s in stated}
    if lo is not None and hi is not None and lo > hi:
        return Limit("unclear", source=first[4], evidence=first[2], mentions=mentions,
                     note="The stated word limits contradict each other.")
    if len(bounds) > 1 and not _compatible(stated):
        return Limit("unclear", source=first[4], evidence=first[2], mentions=mentions,
                     note="Instructions and rubric state different word limits.")
    return Limit("clear", lo, hi, first[4], first[2], mentions=mentions)


def _compatible(stated) -> bool:
    # one statement gives a minimum and another a maximum: that is a range, not a conflict
    mins = {s[0] for s in stated if s[0] is not None and s[1] is None}
    maxs = {s[1] for s in stated if s[1] is not None and s[0] is None}
    ranges = {(s[0], s[1]) for s in stated if s[0] is not None and s[1] is not None}
    return len(mins) <= 1 and len(maxs) <= 1 and len(ranges) <= 1 and not (ranges and (mins or maxs))


def describe(limit: Limit) -> str:
    if limit.minimum is not None and limit.maximum is not None:
        return f"{limit.minimum}–{limit.maximum} words"
    if limit.maximum is not None:
        return f"at most {limit.maximum} words"
    if limit.minimum is not None:
        return f"at least {limit.minimum} words"
    return "no limit"


def judge(draft: str, limit: Limit) -> tuple[str, str, str]:
    """(status, explanation, next_action) for the word-count check."""
    n = count_words(draft)
    if limit.status == "unclear":
        return ("Needs review", f"Draft has {n} words. {limit.note}",
                "Confirm the intended word limit with the instructor, then compare it with the count.")
    lo, hi = limit.minimum, limit.maximum
    if lo is not None and n < lo:
        return "Missing", f"Draft has {n} words; the requirement is {describe(limit)}.", f"Add about {lo - n} words."
    if hi is not None and n > hi:
        return "Missing", f"Draft has {n} words; the requirement is {describe(limit)}.", f"Cut about {n - hi} words."
    return "Present", f"Draft has {n} words; the requirement is {describe(limit)}.", "No change needed for length."
