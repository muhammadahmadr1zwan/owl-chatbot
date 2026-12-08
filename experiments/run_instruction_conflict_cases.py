"""Run the instruction-conflict cases, plus the ordinary okay-draft case, through the running readiness_app server.

Start the app first:  cd readiness_app && python server.py
Then:                 python experiments/run_instruction_conflict_cases.py
Writes experiments/output/instruction_conflict_cases.json and .md. Results are saved exactly as returned.
Word count and instruction issues are computed in Python. Content results come from Purdue GenAI only when
the server reports a configured model; otherwise they are local placeholders marked Needs review.
"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FIX = REPO / "fixtures" / "readiness"
OUT = REPO / "experiments" / "output"
BASE = "http://127.0.0.1:8000"
# --name NAME writes experiments/output/NAME.json/.md, so a new run never overwrites a saved historical one
NAME = sys.argv[sys.argv.index("--name") + 1] if "--name" in sys.argv else "instruction_conflict_cases"


def revision():
    try:
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "readiness_app"], cwd=REPO, capture_output=True, text=True).stdout.strip()
        return rev + (" + uncommitted changes in readiness_app/" if dirty else "")
    except OSError:
        return "unknown"


def check(instructions, draft):
    body = json.dumps({"instructions": instructions, "draft": draft, "rubric": "", "focus": "",
                       "checks": ["checkWordCount", "checkContent"], "mode": "fast"}).encode()
    req = urllib.request.Request(BASE + "/api/check", data=body, headers={"Content-Type": "application/json"}, method="POST")
    started = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=200) as r:
            return json.load(r), round(time.monotonic() - started, 1)
    except urllib.error.HTTPError as exc:
        return {"error": json.load(exc).get("error")}, round(time.monotonic() - started, 1)


def main():
    spec = json.loads((FIX / "instruction_conflicts" / "cases.json").read_text(encoding="utf-8"))
    draft = (FIX / "draft_2_okay.txt").read_text(encoding="utf-8").strip()
    with urllib.request.urlopen(BASE + "/api/health", timeout=10) as r:
        health = json.load(r)
    cases = [{"case": "ordinary_okay_draft", "instructions_file": "assignment_instructions.txt",
              "about": "Unchanged readiness flow: the original synthetic assignment.",
              "expected_word_count": "Present", "expected_issue": None}] + spec["cases"]
    runs = []
    for case in cases:
        instructions = (FIX / case["instructions_file"]).read_text(encoding="utf-8") if "instructions_file" in case else case["instructions"]
        data, wall = check(instructions, draft)
        run = {**case, "instructions": instructions, "wall_seconds": wall, "response": data}
        if "error" not in data:
            wc = next(r for r in data["results"] if r["check"] == "checkWordCount")
            kinds = [i["kind"] for i in data["instruction_issues"]]
            run["actual_word_count"], run["actual_issues"] = wc["status"], kinds
            run["match"] = wc["status"] == case["expected_word_count"] and kinds == ([case["expected_issue"]] if case["expected_issue"] else [])
        runs.append(run)
        print(case["case"], "->", data.get("error") or f"word count {run['actual_word_count']}, issues {run['actual_issues']}, match {run['match']}")

    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    mode = f"Purdue GenAI, model {health['model']}" if health["ai_enabled"] else "local only (no AI model configured; content items are placeholders)"
    rev = revision()
    (OUT / f"{NAME}.json").write_text(json.dumps({"run_at": stamp, "revision": rev, "content_checker": mode, "runs": runs},
                                                 indent=2, ensure_ascii=False), encoding="utf-8")
    lines = ["# readiness_app: instruction-conflict cases through POST /api/check", "",
             f"- {spec['label']}", f"- Run at: {stamp}", f"- Code revision: {rev}", f"- Content checker: {mode}",
             f"- Draft for every case: fixtures/readiness/{spec['draft']}. Cases: `fixtures/readiness/instruction_conflicts/cases.json`.",
             f"- Word count and instruction issues matched expectations in {sum(r.get('match', False) for r in runs)} of {len(runs)} cases.", ""]
    for r in runs:
        lines += [f"## {r['case']}", "", r["about"], "", "Instructions (length lines):", ""]
        lines += [f"> {line}" for line in r["instructions"].splitlines() if "word" in line.lower()] + [""]
        if "error" in r["response"]:
            lines += [f"**Request failed:** {r['response']['error']}", ""]
            continue
        wc = next(x for x in r["response"]["results"] if x["check"] == "checkWordCount")
        lines += [f"Expected word count **{r['expected_word_count']}**, issue {r['expected_issue'] or 'none'}. "
                  f"Actual **{r['actual_word_count']}**, issues {', '.join(r['actual_issues']) or 'none'}. Match: {'yes' if r['match'] else 'NO'}.", "",
                  f"Word count row: {wc['explanation']}" + (f" Next: {wc['next_action']}" if wc["next_action"] else ""), ""]
        for issue in r["response"]["instruction_issues"]:
            lines += [f"Instruction issue, **{issue['title']}**:", ""] + [f"- “{p}”" for p in issue["passages"]]
            lines += ["", issue["explanation"] + (f" Next: {issue['next_action']}" if issue["next_action"] else ""), ""]
        others = [x for x in r["response"]["results"] if x["check"] != "checkWordCount"]
        lines += [f"Other checks still returned {len(others)} content items "
                  f"({', '.join(f'{s}: {sum(x['status'] == s for x in others)}' for s in ('Present', 'Missing', 'Needs review') if any(x['status'] == s for x in others))}).", ""]
    (OUT / f"{NAME}.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT / f"{NAME}.md")


if __name__ == "__main__":
    main()
