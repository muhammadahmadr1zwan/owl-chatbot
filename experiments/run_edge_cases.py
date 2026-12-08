"""Input and failure cases through the running readiness_app server: what a student sees when something is wrong.

Start the app first:  cd readiness_app && python server.py
Then:                 python experiments/run_edge_cases.py [--name NAME]
Writes experiments/output/NAME.json/.md (default edge_cases). Responses are saved exactly as returned.
"""
import json
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FIX = REPO / "fixtures" / "readiness"
OUT = REPO / "experiments" / "output"
BASE = "http://127.0.0.1:8000"
NAME = sys.argv[sys.argv.index("--name") + 1] if "--name" in sys.argv else "edge_cases"
INSTRUCTIONS = (FIX / "assignment_instructions.txt").read_text(encoding="utf-8")
DRAFT = (FIX / "draft_2_okay.txt").read_text(encoding="utf-8")


def post(path, data, content_type="application/json"):
    req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": content_type}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=200) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as exc:
        return exc.code, json.load(exc)


def check(instructions, draft, checks=("checkWordCount", "checkContent")):
    return post("/api/check", json.dumps({"instructions": instructions, "draft": draft, "checks": list(checks)}).encode())


def no_fake_results(status, body):
    return status == 400 and "error" in body and "results" not in body


CASES = [
    ("Empty instructions", "400 with an error, no results", lambda: check("", DRAFT), no_fake_results),
    ("Empty draft", "400 with an error, no results", lambda: check(INSTRUCTIONS, "   "), no_fake_results),
    ("No check selected", "400 'Select at least one check'", lambda: check(INSTRUCTIONS, DRAFT, ()),
     lambda s, b: s == 400 and "Select at least one check" in b.get("error", "")),
    ("Disabled checks only (citations, tone)", "400, disabled checks are ignored", lambda: check(INSTRUCTIONS, DRAFT, ("checkCitations", "checkTone")),
     lambda s, b: s == 400 and "Select at least one check" in b.get("error", "")),
    ("Scanned PDF with no text", "400 'no extractable text', nothing invented",
     lambda: post("/api/extract?ext=pdf", (FIX / "scanned_no_text_example.pdf").read_bytes(), "application/octet-stream"), no_fake_results),
    ("Unsupported file type", "400 with an error", lambda: post("/api/extract?ext=exe", b"MZ\x00\x00", "application/octet-stream"), no_fake_results),
    ("Text file upload", "200 with the file's text", lambda: post("/api/extract?ext=txt", (FIX / "draft_2_okay.txt").read_bytes(), "application/octet-stream"),
     lambda s, b: s == 200 and b.get("text", "").strip()[:40] == DRAFT.strip()[:40]),
    ("Word count only, no limit in instructions", "Word count Not evaluated", lambda: check("Write a reflection on the article.", DRAFT, ("checkWordCount",)),
     lambda s, b: s == 200 and b["results"][0]["status"] == "Not evaluated"),
    ("Word count only on the real assignment", "Word count Present (155 words, 150-250)", lambda: check(INSTRUCTIONS, DRAFT, ("checkWordCount",)),
     lambda s, b: s == 200 and b["results"][0]["status"] == "Present" and "155 words" in b["results"][0]["explanation"]),
]


def main():
    with urllib.request.urlopen(BASE + "/api/health", timeout=10) as r:
        health = json.load(r)
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    runs = []
    for name, expected, call, ok in CASES:
        status, body = call()
        runs.append({"case": name, "expected": expected, "http_status": status, "response": body, "match": bool(ok(status, body))})
        print(name, "->", status, "match" if runs[-1]["match"] else "NO MATCH")
    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    mode = f"Purdue GenAI, model {health['model']}" if health["ai_enabled"] else "local only (no AI model configured)"
    (OUT / f"{NAME}.json").write_text(json.dumps({"run_at": stamp, "revision": rev, "content_checker": mode, "runs": runs},
                                                 indent=2, ensure_ascii=False), encoding="utf-8")
    lines = ["# readiness_app: input and failure cases through the HTTP API", "", f"- Run at: {stamp}", f"- Code revision: {rev}",
             f"- Content checker: {mode}", f"- Matched expectations in {sum(r['match'] for r in runs)} of {len(runs)} cases.", "",
             "| Case | Expected | HTTP | What the app returned | Match |", "|---|---|---|---|---|"]
    for r in runs:
        b = r["response"]
        got = b.get("error") or (f"{b['results'][0]['status']}: {b['results'][0]['explanation']}" if "results" in b else f"text, {len(b.get('text', ''))} characters")
        lines.append(f"| {r['case']} | {r['expected']} | {r['http_status']} | {got.replace('|', '/')} | {'yes' if r['match'] else 'NO'} |")
    (OUT / f"{NAME}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", OUT / f"{NAME}.md")


if __name__ == "__main__":
    main()
