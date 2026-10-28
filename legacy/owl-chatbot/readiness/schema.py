"""
Structured output for the readiness checker, and validation of what the
model returns. Anything that does not validate raises InvalidModelOutput;
the app shows a recoverable error instead of guessing results.
"""

from __future__ import annotations

import json
import re

STATUSES = ("Present", "Missing", "Needs review", "Not evaluated")
MODEL_STATUSES = ("Present", "Missing", "Needs review")
LEVELS = ("Clear", "Needs clarification", "Unable to evaluate")
SOURCES = ("instructions", "rubric")


class InvalidModelOutput(ValueError):
    pass


def parse_json(text: str) -> dict:
    """The model is asked for one JSON object; tolerate a code fence around it, nothing more."""
    s = (text or "").strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", s, re.S)
    if fence:
        s = fence.group(1)
    if not s.startswith("{"):
        start, end = s.find("{"), s.rfind("}")
        if start == -1 or end <= start:
            raise InvalidModelOutput("The checker did not return a JSON object.")
        s = s[start:end + 1]
    try:
        data = json.loads(s)
    except json.JSONDecodeError as exc:
        raise InvalidModelOutput(f"The checker returned malformed JSON ({exc.msg}).") from exc
    if not isinstance(data, dict):
        raise InvalidModelOutput("The checker returned JSON that is not an object.")
    return data


def _str(obj: dict, key: str, where: str, allow_empty: bool = False) -> str:
    v = obj.get(key)
    if not isinstance(v, str) or (not allow_empty and not v.strip()):
        raise InvalidModelOutput(f"{where}: '{key}' must be a non-empty string.")
    return v.strip()


def _str_list(obj: dict, key: str, where: str) -> list[str]:
    v = obj.get(key, [])
    if v is None:
        return []
    if isinstance(v, str):
        v = [v] if v.strip() else []
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        raise InvalidModelOutput(f"{where}: '{key}' must be a list of strings.")
    return [x.strip() for x in v if x.strip()]


def understanding(obj, where: str) -> dict:
    if not isinstance(obj, dict):
        raise InvalidModelOutput(f"{where} is missing.")
    level = _str(obj, "level", where)
    if level not in LEVELS:
        raise InvalidModelOutput(f"{where}: level {level!r} is not one of {', '.join(LEVELS)}.")
    return {"level": level, "reason": _str(obj, "reason", where, allow_empty=True),
            "questions": _str_list(obj, "questions", where)[:3]}


def extraction(data: dict) -> dict:
    """Stage 1: instructions understanding, requirements, rubric conflicts."""
    reqs = data.get("requirements")
    if not isinstance(reqs, list):
        raise InvalidModelOutput("Extraction: 'requirements' must be a list.")
    out = []
    for i, r in enumerate(reqs, 1):
        where = f"Requirement {i}"
        if not isinstance(r, dict):
            raise InvalidModelOutput(f"{where} is not an object.")
        source = _str(r, "source", where).lower()
        if source not in SOURCES:
            raise InvalidModelOutput(f"{where}: source {source!r} must be instructions or rubric.")
        out.append({"requirement": _str(r, "requirement", where), "source": source,
                    "instruction_evidence": _str(r, "instruction_evidence", where)})
    conflicts = []
    for i, c in enumerate(data.get("conflicts") or [], 1):
        if not isinstance(c, dict):
            raise InvalidModelOutput(f"Conflict {i} is not an object.")
        conflicts.append({"description": _str(c, "description", f"Conflict {i}"),
                          "instruction_evidence": _str(c, "instruction_evidence", f"Conflict {i}", True),
                          "rubric_evidence": _str(c, "rubric_evidence", f"Conflict {i}", True)})
    return {"instructions_understanding": understanding(data.get("instructions_understanding"),
                                                        "Instructions understanding"),
            "requirements": out, "conflicts": conflicts}


def evaluation(data: dict) -> dict:
    """Stage 2: draft understanding, one result per requirement id, optional concern feedback."""
    results = data.get("results")
    if not isinstance(results, list):
        raise InvalidModelOutput("Evaluation: 'results' must be a list.")
    out = {}
    for i, r in enumerate(results, 1):
        where = f"Result {i}"
        if not isinstance(r, dict):
            raise InvalidModelOutput(f"{where} is not an object.")
        rid = _str(r, "requirement_id", where)
        status = _str(r, "status", where)
        if status not in MODEL_STATUSES:
            raise InvalidModelOutput(f"{where}: status {status!r} must be one of {', '.join(MODEL_STATUSES)}.")
        out[rid] = {"status": status, "draft_evidence": _str_list(r, "draft_evidence", where)[:3],
                    "explanation": _str(r, "explanation", where),
                    "next_action": _str(r, "next_action", where, allow_empty=True)}
    feedback = []
    for i, f in enumerate(data.get("concern_feedback") or [], 1):
        if not isinstance(f, dict):
            raise InvalidModelOutput(f"Concern feedback {i} is not an object.")
        feedback.append({"suggestion": _str(f, "suggestion", f"Concern feedback {i}"),
                         "draft_evidence": _str_list(f, "draft_evidence", f"Concern feedback {i}")[:2]})
    return {"draft_understanding": understanding(data.get("draft_understanding"), "Draft understanding"),
            "results": out, "concern_feedback": feedback[:3]}
