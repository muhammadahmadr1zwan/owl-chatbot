"""
Run the three SYNTHETIC demonstration cases through the real readiness pipeline
(same code the app uses), all checks selected, and compare with the expected
findings written beforehand in fixtures/readiness/expected_findings.json.

Writes experiments/output/readiness_cases.json and .md. Needs GENAI_API_KEY in .env.
Expected findings are never sent to the model.
"""

from __future__ import annotations

import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "legacy" / "owl-chatbot"))

from readiness import checker, genai, wordcount  # noqa: E402

FIX = ROOT / "fixtures" / "readiness"
OUT = ROOT / "experiments" / "output"
# most specific first: "why the findings matter" must not match plain "findings"
PRIORITY = ["word_count", "reference", "limitation", "implications", "authors_year", "method", "findings"]


def match_key(req_text: str, kind: str, spec: dict) -> str | None:
    if kind == "word_count":
        return "word_count"
    t = req_text.lower()
    keys = {r["key"]: r["match"] for r in spec["requirements"]}
    for key in PRIORITY:
        if key != "word_count" and any(k in t for k in keys[key]):
            return key
    return None


def main() -> int:
    spec = json.loads((FIX / "expected_findings.json").read_text(encoding="utf-8"))
    instructions = (FIX / "assignment_instructions.txt").read_text(encoding="utf-8")
    rubric = (FIX / "rubric.txt").read_text(encoding="utf-8")
    try:
        chk = genai.connect()
    except (genai.ConfigError, genai.ConnectionFailure) as exc:
        print("Blocked:", exc)
        return 2

    started = time.perf_counter()
    extracted = checker.extract_requirements(chk, instructions, rubric)
    report = {"label": spec["label"], "run_at": datetime.now().isoformat(timespec="seconds"),
              "model": chk.model_id, "base_url": genai.BASE_URL,
              "extraction_seconds": extracted["seconds"], "extraction": extracted, "cases": []}
    selected = [r["requirement_id"] for r in extracted["requirements"]]

    for case in spec["cases"]:
        draft = (FIX / case["case"]).read_text(encoding="utf-8")
        result = checker.evaluate(chk, extracted, instructions, rubric, draft, selected)
        rows, seen = [], set()
        for r in result["results"]:
            key = match_key(r["requirement"], r["kind"], spec)
            exp = case["expected"].get(key) if key else None
            seen.add(key)
            rows.append({"requirement_id": r["requirement_id"], "requirement": r["requirement"],
                         "source": r["source"], "expected_key": key,
                         "expected": exp["acceptable"] if exp else None, "actual": r["status"],
                         "match": (r["status"] in exp["acceptable"]) if exp else None,
                         "verified_evidence": r["draft_evidence"], "validation_notes": r["validation_notes"],
                         "explanation": r["explanation"], "next_action": r["next_action"]})
        unmatched = [k for k in case["expected"] if k not in seen]
        report["cases"].append({"case": case["case"], "quality_label": case["quality_label"],
                                "word_count": wordcount.count_words(draft), "seconds": result["seconds"],
                                "draft_understanding": result["input_understanding"]["draft"],
                                "rows": rows, "expected_not_extracted": unmatched})
        print(f"{case['case']}: {sum(1 for x in rows if x['match'])}/{sum(1 for x in rows if x['match'] is not None)} "
              f"match, {result['seconds']} s")
    report["total_seconds"] = round(time.perf_counter() - started, 1)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "readiness_cases.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (OUT / "readiness_cases.md").write_text(render(report), encoding="utf-8")
    print("Wrote", OUT / "readiness_cases.md")
    return 0


def render(rep: dict) -> str:
    ex = rep["extraction"]
    lines = ["# Readiness checker: three synthetic cases (live run)", "",
             f"- {rep['label']}", f"- Run at: {rep['run_at']}", f"- Model: `{rep['model']}` via {rep['base_url']}",
             f"- Extraction: {len(ex['requirements'])} checks in {ex['seconds']} s; "
             f"instructions understanding: {ex['instructions_understanding']['level']}",
             f"- Total wall time: {rep['total_seconds']} s", "", "## Extracted checks", ""]
    for r in ex["requirements"]:
        lines.append(f"- {r['requirement_id']} ({r['source']}{'' if r['evidence_verified'] else ', source NOT verified'}): "
                     f"{r['requirement']}")
    for n in ex["notes"]:
        lines.append(f"- Note: {n}")
    for c in rep["cases"]:
        hits = [x for x in c["rows"] if x["match"] is not None]
        lines += ["", f"## {c['case']} ({c['quality_label']}, {c['word_count']} words, {c['seconds']} s)", "",
                  f"Draft understanding: {c['draft_understanding']['level']}. "
                  f"Matches: {sum(x['match'] for x in hits)}/{len(hits)}.", "",
                  "| ID | Requirement | Expected | Actual | Match | Verified draft evidence | Notes |", "|---|---|---|---|---|---|---|"]
        for x in c["rows"]:
            ev = "<br>".join(f"\u201c{q[:90]}\u201d" for q in x["verified_evidence"]) or "-"
            notes = "<br>".join(x["validation_notes"])[:300] or x["explanation"][:200]
            lines.append(f"| {x['requirement_id']} | {x['requirement']} | {' / '.join(x['expected'] or ['(no expectation)'])} | "
                         f"{x['actual']} | {'yes' if x['match'] else 'NO' if x['match'] is False else '-'} | {ev} | {notes} |")
        if c["expected_not_extracted"]:
            lines.append(f"\nExpected requirements with no extracted check: {', '.join(c['expected_not_extracted'])}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main())
