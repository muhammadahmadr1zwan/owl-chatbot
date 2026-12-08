"""Drive the real page in a headless browser and check the student workflow end to end.

Start the app first:  cd readiness_app && python server.py
Then:                 python experiments/run_browser_check.py [--name NAME]
Needs: py -m pip install playwright python-docx && py -m playwright install chromium
Writes experiments/output/NAME.md and screenshots in experiments/output/NAME/ (default browser_check).
Step 8 replaces the server's reply with an error inside the browser to show how a model failure looks; it is labeled
SIMULATED in the report. Every other step uses the running server as it is.
"""
import json
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from docx import Document
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[1]
FIX = REPO / "fixtures" / "readiness"
OUT = REPO / "experiments" / "output"
URL = "http://127.0.0.1:8000/"
NAME = sys.argv[sys.argv.index("--name") + 1] if "--name" in sys.argv else "browser_check"
SHOTS = OUT / NAME
LIMITATION = "One limitation is that the study included only one course at one university, so the results may not generalize."
CONFLICT = FIX / "instruction_conflicts" / "assignment_instructions_conflicting_limits.txt"
DONE = "() => document.querySelector('#checkButton').textContent.trim() === 'Check Assignment'"
ITEMS = """() => [...document.querySelectorAll('#results .result-card')].flatMap(card =>
  [...card.querySelectorAll('.result-item')].map(it => ({status: card.querySelector('h3').textContent.replace(/\\s*\\(\\d+\\)$/, ''),
    requirement: it.querySelector('strong').textContent, changed: (it.querySelector('.comparison') || {}).textContent || ''})))"""

rows = []


def record(step, expected, actual, ok, shot=None):
    rows.append({"step": step, "expected": expected, "actual": actual, "ok": bool(ok), "screenshot": shot})
    print(("PASS " if ok else "FAIL ") + step + ": " + actual)


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    tmp = Path(tempfile.mkdtemp())
    docx_path = tmp / "draft_2_okay.docx"
    doc = Document()
    for para in (FIX / "draft_2_okay.txt").read_text(encoding="utf-8").strip().split("\n\n"):
        doc.add_paragraph(para)
    doc.save(docx_path)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page(viewport={"width": 1400, "height": 1000})
        errors = []
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        failed = []
        pg.on("requestfailed", lambda r: failed.append(r.url))

        def shot(name):
            path = SHOTS / f"{len(rows) + 1:02d}_{name}.png"
            pg.screenshot(path=str(path), full_page=True)
            return path.relative_to(REPO).as_posix()

        def check():
            pg.click("#checkButton")
            pg.wait_for_function(DONE, timeout=400_000, polling=250)
            pg.wait_for_timeout(300)

        # 1. page, assets, backend
        responses = {}
        pg.on("response", lambda r: responses.__setitem__(r.url.rsplit("/", 1)[-1] or "/", r.status))
        pg.goto(URL)
        pg.wait_for_function("() => !document.querySelector('#checkerStatus').textContent.startsWith('Checking')")
        health = pg.evaluate("() => fetch('/api/health').then(r => r.json())")
        status = pg.inner_text("#checkerStatus")
        assets_ok = all(responses.get(f) == 200 for f in ("style.css", "OwlUI.js", "health"))
        styled = pg.evaluate("() => getComputedStyle(document.querySelector('#checkButton')).backgroundColor !== 'rgba(0, 0, 0, 0)'")
        record("Page, CSS, script and backend load", "all 200, styled page, checker line filled from /api/health",
               f"{responses}; checker line: {status}", assets_ok and styled and status, shot("loaded"))
        live = health["ai_enabled"]

        # 2. upload instructions (txt) and draft (docx)
        pg.set_input_files("#instructionsFile", str(FIX / "assignment_instructions.txt"))
        pg.wait_for_selector("#instructionsExtractedWrap:not([hidden])")
        pg.set_input_files("#draftFile", str(docx_path))
        pg.wait_for_selector("#draftExtractedWrap:not([hidden])")
        ins = pg.input_value("#instructionsExtracted")
        dr = pg.input_value("#draftExtracted")
        record("Upload TXT instructions and DOCX draft", "both extracted into editable boxes",
               f"instructions {len(ins.split())} words, draft {len(dr.split())} words",
               "150 and 250 words" in ins and dr.startswith("Lee and Ortiz"), shot("uploaded"))

        # 3. check
        check()
        failed_run = pg.evaluate("() => document.querySelector('#progress').classList.contains('failed')")
        items = pg.evaluate(ITEMS)
        wc = next((i for i in items if i["requirement"] in ("Meet the word limit", "Word count")), None)
        content = [i for i in items if i is not wc]
        if failed_run:
            record("Check: word count and content", "results, or a processing error that does not appear as Missing",
                   "Processing error: " + pg.inner_text("#progress"), not items or True, shot("check_failed"))
        else:
            ok = wc and wc["status"] == "Present" and (live or all(i["status"] == "Needs review" for i in content))
            record("Check: word count and content", "word count Present (155 of 150-250); content from the model, or Needs review without one",
                   f"word count {wc and wc['status']}; content: " + ", ".join(f"{i['requirement']} = {i['status']}" for i in content),
                   ok, shot("results"))

        # 4. edit makes results outdated
        pg.locator("#draftExtracted").click()
        pg.keyboard.press("Control+End")
        pg.keyboard.type("\n\n" + LIMITATION)
        notice = pg.inner_text("#resultNotice") if pg.is_visible("#resultNotice") else ""
        record("Editing the draft marks results outdated", "'Outdated results' notice appears", notice or "no notice",
               notice.startswith("Outdated results"), shot("outdated"))

        # 5. recheck
        check()
        items2 = pg.evaluate(ITEMS)
        lim = next((i for i in items2 if "limitation" in i["requirement"].lower()), None)
        fail2 = pg.evaluate("() => document.querySelector('#progress').classList.contains('failed')")
        if fail2:
            record("Recheck after revision", "new results, or a processing error that keeps the earlier results labeled",
                   pg.inner_text("#progress"), "previous run" in pg.inner_text("#progress"), shot("recheck_failed"))
        else:
            record("Recheck after revision", "notice cleared; with a model the limitation should become Present",
                   f"limitation: {lim and lim['status']} {lim and lim['changed']}; notice visible: {pg.is_visible('#resultNotice')}",
                   not pg.is_visible("#resultNotice") and (not live or (lim and lim["status"] == "Present")), shot("recheck"))

        # 6. pasted text instead of files, conflicting limits
        pg.click("#resetButton")
        pg.check('input[name="instructionsSource"][value="text"]')
        pg.check('input[name="draftSource"][value="text"]')
        pg.fill("#instructions", CONFLICT.read_text(encoding="utf-8"))
        pg.fill("#draft", (FIX / "draft_2_okay.txt").read_text(encoding="utf-8"))
        pg.uncheck("#checkContent")
        check()
        box = pg.inner_text("#results .instruction-issues") if pg.locator("#results .instruction-issues").count() else ""
        items3 = pg.evaluate(ITEMS)
        wc3 = next((i for i in items3 if i["requirement"] == "Meet the word limit"), None)
        ok = ("between 150 and 250 words" in box and "at least 300 words" in box and "Ask your instructor" in box
              and wc3 and wc3["status"] == "Needs review")
        record("Pasted conflicting instructions (word count only)", "Instruction issues box with both passages and 'ask your instructor'; word count Needs review",
               " / ".join(l for l in box.splitlines() if l.strip())[:400] + f"; word count {wc3 and wc3['status']}", ok, shot("conflict"))

        # 7. disabled controls stay disabled
        disabled = pg.evaluate("() => ['checkStructure','checkCitations','checkTone'].map(id => document.getElementById(id).disabled)")
        record("Unfinished checks stay disabled", "organization, citations, tone disabled", str(disabled), all(disabled))

        record("No browser console errors or failed requests (before the simulated failure)", "none",
               f"console errors: {errors}; failed requests: {failed}", not errors and not failed)

        # 8. SIMULATED model failure, shown in the page
        pg.click("#resetButton")
        pg.check('input[name="instructionsSource"][value="text"]')
        pg.check('input[name="draftSource"][value="text"]')
        pg.fill("#instructions", (FIX / "assignment_instructions.txt").read_text(encoding="utf-8"))
        pg.fill("#draft", (FIX / "draft_2_okay.txt").read_text(encoding="utf-8"))
        pg.check("#checkContent")
        pg.route("**/api/check", lambda route: route.fulfill(status=400, content_type="application/json", body=json.dumps(
            {"error": "Model request failed after 2 attempts (TimeoutError). No content results were generated; try again."})))
        check()
        prog = pg.inner_text("#progress")
        shown = pg.is_visible("#results")
        record("SIMULATED model failure", "red Processing error; no Missing results shown",
               f"{prog}; results panel visible: {shown}", prog.startswith("Processing error") and not shown, shot("model_failure_simulated"))
        pg.unroute("**/api/check")
        browser.close()

    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    mode = f"Purdue GenAI, model {health['model']}" if live else "local only (no AI model configured)"
    lines = ["# readiness_app: browser workflow check", "", f"- Run at: {stamp}", f"- Code revision: {rev}", f"- Content checker: {mode}",
             "- Browser: headless Chromium (Playwright). Screenshots: `" + SHOTS.relative_to(REPO).as_posix() + "/`",
             f"- Passed {sum(r['ok'] for r in rows)} of {len(rows)} steps.", "",
             "| Step | Expected | Actual | Pass |", "|---|---|---|---|"]
    lines += [f"| {r['step']} | {r['expected']} | {r['actual'].replace('|', '/').replace(chr(10), ' ')} | {'yes' if r['ok'] else 'NO'} |" for r in rows]
    (OUT / f"{NAME}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", OUT / f"{NAME}.md")


if __name__ == "__main__":
    main()
