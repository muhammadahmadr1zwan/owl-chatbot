"""
Records the assignment-readiness demo for readiness_app/ (live Purdue GenAI calls) in Chromium.
Only the browser page is captured. Captions are an overlay added by this script, not app UI,
and every caption that states a result is built from what the page shows at that moment.

  1. cd readiness_app && python server.py
  2. python experiments/record_web_app_demo.py
  3. python experiments/encode_web_app_demo.py
Writes demos/assignment_readiness_raw.webm and demos/assignment_readiness_timeline.json.
"""
import json
import shutil
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "readiness"
OUT = ROOT / "demos"
URL = "http://127.0.0.1:8000/"
W, H = 1920, 1080
ZOOM = 1.25
LIMITATION_SENTENCE = ("One limitation is that the study included only one course at one university, "
                       "so the results may not generalize.")

CAPTION_JS = """(t) => {
  let el = document.getElementById('demo-caption');
  if (!el) {
    el = document.createElement('div'); el.id = 'demo-caption';
    el.style.cssText = 'position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:999999;pointer-events:none;' +
      'background:rgba(20,20,20,0.92);color:#fff;border:2px solid #cfb991;border-radius:10px;padding:12px 22px;' +
      'font:600 19px Segoe UI,Arial,sans-serif;max-width:1350px;text-align:center;box-shadow:0 4px 18px rgba(0,0,0,.35)';
    document.body.appendChild(el);
  }
  el.innerHTML = '<span style="color:#cfb991">DEMO NOTE · </span>' + t;
  el.style.display = t ? 'block' : 'none';
}"""

RESULTS_JS = """() => { let n = 0; return [...document.querySelectorAll('#results .result-card')].flatMap(card => {
  const status = card.querySelector('h3').textContent.replace(/\\s*\\(\\d+\\)$/, '');
  return [...card.querySelectorAll('.result-item')].map(it => { it.dataset.demo = 'r' + (++n); return {
    status, requirement: it.querySelector('strong').textContent,
    evidence: (it.querySelector('.evidence') || {}).textContent || '',
    changed: (it.querySelector('.comparison') || {}).textContent || '',
    sel: `[data-demo="r${n}"]`}; });
}); }"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Demo:
    def __init__(self, page):
        self.pg = page
        self.t0 = time.perf_counter()
        self.waits = []

    def cap(self, text, hold=0.0):
        self.pg.evaluate(CAPTION_JS, text)
        self.pause(hold)

    def pause(self, s):
        self.pg.wait_for_timeout(int(s * 1000))

    def show(self, selector, block="center", hold=1.2):
        self.pg.evaluate("([s, b]) => document.querySelector(s).scrollIntoView({behavior: 'smooth', block: b})", [selector, block])
        self.pause(hold)

    def highlight(self, selector, on=True):
        self.pg.evaluate("([s, on]) => { const e = document.querySelector(s); e.style.outline = on ? '4px solid #cfb991' : '';"
                         " e.style.outlineOffset = '6px'; e.style.borderRadius = '6px'; }", [selector, on])

    def check(self):
        """Click Check Assignment and wait for the real response; stop the recording on a processing error."""
        self.show("#checkButton", hold=0.8)
        start = time.perf_counter() - self.t0
        self.pg.click("#checkButton")
        self.pg.wait_for_function("() => document.querySelector('#checkButton').textContent.trim() === 'Check Assignment'",
                                  timeout=400_000, polling=500)
        self.waits.append((start + 0.8, time.perf_counter() - self.t0))
        failed = self.pg.evaluate("() => document.querySelector('#progress').classList.contains('failed')")
        if failed:
            raise RuntimeError("Processing error during recording: " + self.pg.inner_text("#progress"))
        self.pause(0.5)

    def results(self):
        return self.pg.evaluate(RESULTS_JS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    vid_dir = OUT / "_video_tmp"
    shutil.rmtree(vid_dir, ignore_errors=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": W, "height": H}, record_video_dir=str(vid_dir),
                                  record_video_size={"width": W, "height": H})
        pg = ctx.new_page()
        d = Demo(pg)
        pg.goto(URL)
        pg.evaluate(f"document.documentElement.style.zoom = '{ZOOM}'")
        pg.wait_for_function("() => !document.querySelector('#checkerStatus').textContent.startsWith('Checking')")
        model_line = pg.inner_text("#checkerStatus")
        if not pg.evaluate("() => fetch('/api/health').then(r => r.json()).then(h => h.ai_enabled)"):
            raise RuntimeError("AI checker is not configured: " + model_line)

        # 0:00 intro
        d.cap("Assignment readiness: does a student draft meet the assignment's explicit requirements? "
              "This is a live run through Purdue GenAI. The assignment and draft are synthetic examples.", 7)
        d.cap("It reports Present / Missing / Needs review with evidence. It does not grade.", 4)

        # 0:15 inputs
        d.show("#instructionsUpload", "start", 0.5)
        d.cap("Step 1 · Upload the assignment instructions (TXT, text-based PDF or DOCX; pasting also works).", 1)
        pg.set_input_files("#instructionsFile", str(FIX / "assignment_instructions.txt"))
        pg.wait_for_selector("#instructionsExtractedWrap:not([hidden])")
        d.show("#instructionsExtractedWrap", hold=0.5)
        d.cap("The extracted text is shown and can be corrected. Note the 150–250 word limit and the five required elements.", 7)
        d.show("#draftUpload", "start", 0.5)
        d.cap("Step 2 · Upload the student draft. This one is an 'okay' draft written without an explicit limitation.", 1)
        pg.set_input_files("#draftFile", str(FIX / "draft_2_okay.txt"))
        pg.wait_for_selector("#draftExtractedWrap:not([hidden])")
        d.show("#draftExtractedWrap", hold=0.5)
        d.cap("It mentions one course at one university, and that instructors also graded, but never calls either a limitation.", 7)

        # 0:45 input understanding + checks
        d.show("#understanding", "center", 0.5)
        d.cap("Input understanding confirms both texts were read.", 3.5)
        d.show("#checkWordCount", "start", 0.5)
        d.cap("Step 3 · Selected checks: word count (calculated in Python) and required content (Purdue GenAI). "
              "Checks without a tested prompt are disabled and labeled Not available yet.", 7)
        d.show("#checkerStatus", "center", 0.5)
        d.highlight("#checkerStatus")
        d.cap(f"The connected checker is shown here: {esc(model_line)}. The model can be changed with one setting (OWL_AI_MODEL).", 5)
        d.highlight("#checkerStatus", False)

        # 1:00 run
        d.cap("Step 4 · Check Assignment sends the instructions and draft to Purdue GenAI.", 1.5)
        d.check()
        d.cap("", 0)
        d.show(".results-panel", "start", 0.8)
        counts = pg.inner_text("#results .run-summary h3")
        d.cap(f"Returned by the model in this run: {esc(counts)}. The summary sentence is the model's own.", 6)
        d.highlight("#results .provenance")
        d.cap("Provenance: live model, model name and processing time. Every quotation shown was checked against the draft.", 5)
        d.highlight("#results .provenance", False)

        # 1:45 one Present, one Missing
        res = d.results()
        present = next((r for r in res if r["status"] == "Present" and r["evidence"]), None)
        limit = next((r for r in res if "limitation" in r["requirement"].lower()), None)
        if present:
            d.show(present["sel"], hold=0.5)
            d.highlight(present["sel"])
            d.cap(f"Present: \u201c{esc(present['requirement'])}\u201d. The quote is copied from the draft and verified to exist there. "
                  "A matching quote supports the finding; it does not prove the judgment.", 8)
            d.highlight(present["sel"], False)
        if limit:
            d.show(limit["sel"], hold=0.5)
            d.highlight(limit["sel"])
            if limit["status"] in ("Missing", "Needs review"):
                d.cap(f"{limit['status']}: the limitation. Facts that only imply a weakness are not counted as a stated limitation. "
                      "One short next action is given.", 8)
            else:
                d.cap(f"The limitation item came back {limit['status']} in this run.", 6)
            d.highlight(limit["sel"], False)
        others = [r for r in res if r["status"] != "Present" and r is not limit]
        if others:
            d.show(others[0]["sel"], hold=0.5)
            d.cap(f"Also {others[0]['status']}: \u201c{esc(others[0]['requirement'])}\u201d.", 5)

        # 2:15 revise and recheck
        d.show("#draftExtractedWrap", "center", 0.5)
        d.cap("Step 5 · Revise: add an explicit limitation sentence to the draft, then check again.", 1)
        box = pg.locator("#draftExtracted")
        box.click()
        pg.keyboard.press("Control+End")
        pg.keyboard.type("\n\n" + LIMITATION_SENTENCE, delay=15)
        d.pause(1)
        d.show("#resultNotice", "center", 0.5)
        d.cap("Earlier results are marked outdated as soon as the draft changes.", 4)
        d.check()
        d.cap("", 0)
        d.show(".results-panel", "start", 0.8)
        counts2 = pg.inner_text("#results .run-summary h3")
        d.cap(f"Rechecked: {esc(counts2)}.", 4)
        res2 = d.results()
        changed = [r for r in res2 if r["changed"]]
        limit2 = next((r for r in res2 if "limitation" in r["requirement"].lower()), None)
        target = limit2 or (changed[0] if changed else None)
        if target:
            d.show(target["sel"], hold=0.5)
            d.highlight(target["sel"])
            note = f" ({esc(target['changed'])})" if target["changed"] else ""
            d.cap(f"Limitation is now {target['status']}{note}.", 6)
            d.highlight(target["sel"], False)
        if changed:
            d.cap("Status changes from the previous run: " + "; ".join(esc(f"{r['requirement']}: {r['changed'].replace('Changed: ', '')}") for r in changed) + ".", 7)

        # final
        d.show(".results-panel", "start", 0.5)
        d.cap("Current limits: one checker call per run; no OCR for scanned files; Organization, Citations, Tone and the "
              "second reviewer are not available yet. Model judgments still need human review.", 9)
        d.cap("Next: test on real course assignments and add reusable prompts for the disabled checks.", 5)
        d.cap("", 1)

        video_path = pg.video.path()
        ctx.close()
        browser.close()
    raw = OUT / "assignment_readiness_raw.webm"
    shutil.move(video_path, raw)
    shutil.rmtree(vid_dir, ignore_errors=True)
    (OUT / "assignment_readiness_timeline.json").write_text(json.dumps({"model_waits_s": d.waits}, indent=1))
    print("wrote", raw, "waits:", [(round(a, 1), round(b, 1)) for a, b in d.waits])


if __name__ == "__main__":
    main()
