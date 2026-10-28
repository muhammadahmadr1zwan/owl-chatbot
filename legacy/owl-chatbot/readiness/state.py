"""Which results are still current. Anything that affects evaluation goes into the fingerprint."""

from __future__ import annotations

import hashlib
import json


def fingerprint(instructions: str, rubric: str = "", draft: str | None = None, concern: str | None = None,
                selected_ids: list[str] | None = None) -> str:
    payload = [instructions, rubric or ""]
    if draft is not None:
        payload += [draft, concern or "", sorted(selected_ids or [])]
    return hashlib.sha256(json.dumps(payload).encode("utf-8")).hexdigest()


def results_current(result: dict | None, instructions: str, rubric: str, draft: str, concern: str,
                    selected_ids: list[str]) -> bool:
    return bool(result) and result["fingerprint"] == fingerprint(instructions, rubric, draft, concern, selected_ids)


def checks_current(extracted: dict | None, instructions: str, rubric: str) -> bool:
    return bool(extracted) and extracted["fingerprint"] == fingerprint(instructions, rubric)


def effort(n_content_checks: int, draft_words: int, has_rubric: bool, has_concern: bool) -> tuple[str, str]:
    """Rough relative effort for one evaluation run. Not a time estimate."""
    score = n_content_checks + draft_words / 300 + has_rubric + has_concern
    if score <= 5:
        return "Low", "green"
    if score <= 10:
        return "Medium", "orange"
    return "High", "red"
