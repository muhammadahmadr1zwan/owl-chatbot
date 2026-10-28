"""
Quote verification. A quote counts as verified only if it appears in the
source text after conservative normalization:
  - runs of whitespace (spaces, tabs, line breaks) compare as one space
  - curly quotes/apostrophes compare as straight ones, en/em dashes as hyphens
Nothing else is forgiven: no case folding, no ellipses, no paraphrase.
The span returned is cut from the original source, not the model's quote.
"""

from __future__ import annotations

from dataclasses import dataclass

MIN_QUOTE_WORDS = 3

_CHAR_MAP = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"})


@dataclass
class Check:
    quote: str
    verified: bool
    source_text: str = ""   # exact text from the source when verified
    reason: str = ""


def _normalize(text: str) -> tuple[str, list[int]]:
    """Normalized text plus, for each normalized char, its index in the original."""
    out, index = [], []
    prev_space = True
    for i, ch in enumerate(text.translate(_CHAR_MAP)):
        if ch.isspace():
            if not prev_space:
                out.append(" ")
                index.append(i)
            prev_space = True
        else:
            out.append(ch)
            index.append(i)
            prev_space = False
    if out and out[-1] == " ":
        out.pop()
        index.pop()
    return "".join(out), index


def verify(quote: str, source: str) -> Check:
    q = (quote or "").translate(_CHAR_MAP).strip().strip('"').strip()
    if not q:
        return Check(quote, False, reason="empty quote")
    if "..." in q or "\u2026" in q:
        return Check(quote, False, reason="quotes with ellipses are not accepted")
    if len(q.split()) < MIN_QUOTE_WORDS:
        return Check(quote, False, reason=f"quote is shorter than {MIN_QUOTE_WORDS} words")
    nq, _ = _normalize(q)
    ns, idx = _normalize(source or "")
    pos = ns.find(nq)
    if pos == -1:
        return Check(quote, False, reason="not found in the source text")
    start, end = idx[pos], idx[pos + len(nq) - 1] + 1
    return Check(quote, True, source_text=source[start:end])
