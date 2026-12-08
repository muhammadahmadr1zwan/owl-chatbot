"""Run the synthetic readiness cases through the running readiness_app server (POST /api/check).

Start the app first:  cd readiness_app && python server.py
Then:                 python experiments/run_web_app_cases.py
Writes experiments/output/web_app_cases.json and .md. Findings are saved exactly as returned.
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
URL = "http://127.0.0.1:8000/api/check"
# --name NAME writes experiments/output/NAME.json/.md, so a new run never overwrites a saved historical one
NAME = sys.argv[sys.argv.index("--name") + 1] if "--name" in sys.argv else "web_app_cases"


def revision():
    try:
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "readiness_app"], cwd=REPO, capture_output=True, text=True).stdout.strip()
        return rev + (" + uncommitted changes in readiness_app/" if dirty else "")
    except OSError:
        return "unknown"
LIMITATION_SENTENCE = ("One limitation is that the study included only one course at one university, "
                       "so the results may not generalize.")


def check(instructions, draft):
    body = json.dumps({"instructions": instructions, "draft": draft, "rubric": "", "focus": "",
                       "checks": ["checkWordCount", "checkContent"], "mode": "fast"}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"}, method="POST")
    started = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=200) as r:
            return json.load(r), round(time.monotonic() - started, 1)
    except urllib.error.HTTPError as exc:
        return {"error": json.load(exc).get("error")}, round(time.monotonic() - started, 1)


def match(results, spec):
    """For each expected key, find the first result whose requirement text contains a keyword."""
    out, used = {}, set()
    # Most specific keys first, so "Findings importance" goes to implications rather than findings.
    order = sorted(spec["requirements"], key=lambda q: q["key"] == "findings")
    for req in order:
        for r in results:
            text = r["requirement"].lower()
            if r["id"] not in used and any(k in text for k in req["match"]):
                out[req["key"]] = r
                used.add(r["id"])
                break
    return out


def main():
    spec = json.loads((FIX / "expected_findings_web_app.json").read_text(encoding="utf-8"))
    instructions = (FIX / "assignment_instructions.txt").read_text(encoding="utf-8")
    runs = []
    cases = [(c["case"], c["quality_label"], c["expected"], (FIX / c["case"]).read_text(encoding="utf-8").strip())
             for c in spec["cases"]]
    okay = next(c for c in cases if c[0] == "draft_2_okay.txt")
    revised = dict(okay[2], limitation=["Present"])
    cases.append(("draft_2_okay.txt + added limitation sentence", "Okay draft after revision", revised,
                  okay[3] + "\n\n" + LIMITATION_SENTENCE))
    rescore = "--rescore" in sys.argv
    if rescore:
        saved = json.loads((OUT / f"{NAME}.json").read_text(encoding="utf-8"))
        stamp, saved_runs = saved["run_at"], {r["case"]: r for r in saved["runs"]}
    for name, label, expected, draft in cases:
        if rescore:
            data, wall = saved_runs[name]["response"], saved_runs[name]["wall_seconds"]
        else:
            data, wall = check(instructions, draft)
        run = {"case": name, "quality_label": label, "wall_seconds": wall, "response": data, "comparison": []}
        if "error" not in data:
            found = match(data["results"], spec)
            for key, acceptable in expected.items():
                r = found.get(key)
                run["comparison"].append({"key": key, "expected": acceptable, "actual": r["status"] if r else "not returned",
                                          "match": bool(r) and r["status"] in acceptable})
        runs.append(run)
        print(name, "->", data.get("error") or f"{sum(c['match'] for c in run['comparison'])}/{len(run['comparison'])} match, {wall} s")

    if not rescore:
        stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    rev = saved.get("revision", "not recorded") if rescore else revision()
    (OUT / f"{NAME}.json").write_text(json.dumps({"run_at": stamp, "revision": rev, "endpoint": URL, "runs": runs}, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["# readiness_app: synthetic cases through POST /api/check (live)", "",
             f"- {spec['label']}", f"- Run at: {stamp}", f"- Code revision: {rev}",
             f"- Expectations: `fixtures/readiness/expected_findings_web_app.json` ({spec['written']})"]
    if spec.get("amendment"):
        lines.append(f"- Matcher amendment: {spec['amendment']}")
    lines.append("")
    for run in runs:
        data = run["response"]
        lines.append(f"## {run['case']} ({run['quality_label']})")
        if "error" in data:
            lines += ["", f"**Processing error:** {data['error']}", ""]
            continue
        n = sum(c["match"] for c in run["comparison"])
        lines += ["", f"Model `{data['model']}`, {data['seconds']} s model time, {run['wall_seconds']} s total. "
                      f"Matches: {n}/{len(run['comparison'])}.", "", f"Summary: {data['summary']}", "",
                  "| Requirement | Status | Evidence / explanation | Next action | Source |", "|---|---|---|---|---|"]
        for r in data["results"]:
            ev = f"“{r['evidence']}”" if r["evidence"] else r["explanation"]
            lines.append(f"| {r['requirement']} | {r['status']} | {ev.replace('|', '/')} | {r['next_action'] or '—'} | {r['source']} |")
        lines += ["", "| Expected key | Acceptable | Actual | Match |", "|---|---|---|---|"]
        lines += [f"| {c['key']} | {', '.join(c['expected'])} | {c['actual']} | {'yes' if c['match'] else 'NO'} |" for c in run["comparison"]]
        if data["notes"]:
            lines += ["", "Validation notes:"] + [f"- {x}" for x in data["notes"]]
        lines.append("")
    (OUT / f"{NAME}.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT / f"{NAME}.md")


if __name__ == "__main__":
    main()
