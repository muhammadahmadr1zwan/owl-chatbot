"""
Records the meeting demo: drives the real app (live Purdue GenAI calls) in Chromium and
saves the browser page as video. Captions are a demo overlay added by this script, not app UI.

  1. cd legacy/owl-chatbot && streamlit run app.py --server.port 8765
  2. python experiments/record_readiness_demo.py
Writes experiments/output/readiness_demo_raw.webm and readiness_demo_timeline.json.
"""

import json
import shutil
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "readiness"
OUT = ROOT / "experiments" / "output"
URL = "http://localhost:8765/Assignment_Readiness"
W, H = 1440, 900
DRAFT_BOX = "Student draft text (paste here, or review/correct the uploaded text)"

CAPTION_JS = """(t) => {
  let el = document.getElementById('demo-caption');
  if (!el) {
    el = document.createElement('div'); el.id = 'demo-caption';
    el.style.cssText = 'position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:999999;' +
      'background:rgba(0,0,0,0.85);color:#fff;border:2px solid #CEB888;border-radius:10px;padding:12px 22px;' +
      'font:600 20px Segoe UI,sans-serif;max-width:1150px;text-align:center;box-shadow:0 4px 18px rgba(0,0,0,.5)';
    document.body.appendChild(el);
  }
  el.innerHTML = '<span style="color:#CEB888">DEMO NOTE · </span>' + t;
  el.style.display = t ? 'block' : 'none';
}"""

SCROLL_JS = """(text) => {
  const els = [...document.querySelectorAll('h1,h2,h3,p,span,div,label')].filter(e => e.childElementCount === 0 && e.textContent.trim().startsWith(text));
  if (els.length) els[0].scrollIntoView({behavior: 'smooth', block: 'start'});
}"""


class Demo:
    def __init__(self, page):
        self.pg = page
        self.t0 = time.perf_counter()
        self.waits = []          # (start, end) seconds into the video spent waiting on the model

    def cap(self, text, hold=0.0):
        self.pg.evaluate(CAPTION_JS, text)
        self.pause(hold)

    def pause(self, s):
        self.pg.wait_for_timeout(int(s * 1000))

    def scroll_to(self, text, hold=1.5):
        self.pg.evaluate(SCROLL_JS, text)
        self.pause(hold)

    def scroll_by(self, dy, hold=1.2):
        self.pg.mouse.move(W * 0.6, H * 0.5)
        self.pg.mouse.wheel(0, dy)
        self.pause(hold)

    def model_wait(self, spinner_text):
        start = time.perf_counter() - self.t0
        spin = self.pg.get_by_text(spinner_text)
        try:
            spin.wait_for(state="visible", timeout=10_000)
        except Exception:
            pass
        spin.wait_for(state="hidden", timeout=400_000)
        self.waits.append((start, time.perf_counter() - self.t0))
        self.pause(0.8)

    def upload(self, field, path):
        inp = self.pg.locator("input[type=file]").nth({"instructions": 0, "draft": 1, "rubric": 2}[field])
        inp.set_input_files(str(path))
        self.pause(2.0)

    def statuses(self):
        """Statuses as currently displayed in the (current) results table: {'R1': 'Present', ...}."""
        return self.pg.evaluate("""() => {
          const t = document.querySelector('table.rd'); const out = {};
          if (!t) return out;
          for (const tr of t.querySelectorAll('tr')) {
            const td = tr.querySelectorAll('td'); if (td.length < 2) continue;
            out[td[0].querySelector('b').textContent.trim()] = td[1].textContent.replace(/^[^A-Za-z]+/, '').trim();
          }
          return out;
        }""")

    def summary(self):
        st = self.statuses()
        order = ["Present", "Missing", "Needs review", "Not evaluated"]
        return ", ".join(f"{sum(v == s for v in st.values())} {s}" for s in order if s in st.values()), st

    def draft_level(self):
        return self.pg.evaluate("""() => {
          for (const b of document.querySelectorAll('b')) if (b.textContent.trim() === 'Draft:')
            return b.parentElement.querySelector('.pill').textContent.trim();
          return '';
        }""")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    vid_dir = OUT / "_video_tmp"
    shutil.rmtree(vid_dir, ignore_errors=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": W, "height": H}, record_video_dir=str(vid_dir),
                                  record_video_size={"width": W, "height": H}, color_scheme="dark")
        pg = ctx.new_page()
        d = Demo(pg)
        pg.goto(URL)
        pg.get_by_text("Assignment Readiness Check").first.wait_for()
        d.cap("Assignment Readiness Check: checks a draft against the assignment's own explicit requirements. "
              "Live run on Purdue GenAI. The example assignment is synthetic.", 6)

        # ---- inputs: uploads, a rejected scanned PDF, editable preview
        d.cap("Step 1 · Upload the assignment instructions (.txt). Pasting works too.", 1.5)
        d.upload("instructions", FIX / "assignment_instructions.txt")
        d.cap("The extracted text is shown in an editable box, so you can correct it before checking.", 3.5)
        d.cap("A scanned PDF with no text layer is rejected with a clear message. No OCR is attempted.", 1.0)
        d.upload("draft", FIX / "scanned_no_text_example.pdf")
        d.pause(4)
        d.cap("Upload a readable draft instead (Case 1: complete, high-quality example).", 1.0)
        d.upload("draft", FIX / "draft_1_complete.txt")
        d.pause(2.5)
        d.cap("The word count is calculated in Python, and the counting rule is shown.", 3.5)
        d.cap("Optional inputs: a rubric (adds explicit criteria) and the student's main concern.", 1)
        pg.get_by_text("Optional: rubric and your main concern").click()
        d.pause(1)
        d.upload("rubric", FIX / "rubric.txt")
        d.scroll_by(350, 2.5)

        # ---- extract checks
        d.scroll_to("2 · Proposed checks", 0.5)
        d.cap("Step 2 · Extract explicit requirements. Generic writing advice is not added.", 1)
        pg.get_by_role("button", name="Extract checks from instructions").click()
        d.model_wait("Reading the instructions")
        d.scroll_to("2 · Proposed checks", 0.5)
        d.cap("Each check is traced to an exact passage in the instructions or rubric. R6 comes from the rubric.", 5)
        d.scroll_by(300, 0.5)
        d.cap("The word range is read from the instructions and checked in Python, not by the model. "
              "All checks are selected by default.", 5)

        # ---- evaluate case 1
        d.scroll_to("3 · Evaluate", 0.5)
        d.cap("Step 3 · Default mode. Fast and Comprehensive are labeled as not available yet. "
              "Effort is a rough relative estimate, not a time.", 5)
        pg.get_by_role("button", name="Evaluate draft").click()
        d.model_wait("Checking the draft")
        d.scroll_to("4 · Results", 0.5)
        d.cap(f"Case 1 · complete draft: {d.summary()[0]}.", 3)
        d.scroll_by(420, 0.5)
        d.cap("Every quote shown has been verified to appear word for word in the draft.", 6)

        # ---- case 2: outdated, then results
        d.scroll_to("Synthetic demo cases", 0.5)
        d.cap("Case 2 · okay draft. Swap in a different draft and keep the same instructions.", 1)
        pg.get_by_text("Synthetic demo cases").click()
        d.pause(0.8)
        pg.get_by_role("combobox").first.click()
        pg.get_by_role("option", name="2 - Okay / needs improvement").click()
        d.pause(0.8)
        pg.get_by_role("button", name="Swap in this draft only").click()
        d.pause(1.5)
        d.scroll_to("4 · Results", 0.5)
        d.cap("The draft changed, so the previous results are marked Outdated until it is evaluated again.", 5)
        d.scroll_to("3 · Evaluate", 0.3)
        pg.get_by_role("button", name="Evaluate draft").click()
        d.model_wait("Checking the draft")
        d.scroll_to("4 · Results", 0.5)
        text, st = d.summary()
        d.cap(f"Case 2: {text}.", 2.5)
        d.scroll_by(420, 0.5)
        if st.get("R4") in ("Missing", "Needs review"):
            d.cap("R4: the draft mentions a single course but never states it as a limitation. "
                  f"An inferred weakness is not counted, so R4 is {st['R4']}.", 7)
        else:
            d.cap(f"R4 (limitation) came back {st.get('R4')} in this run.", 5)
        d.scroll_by(380, 0.5)
        d.cap("Required fixes are short and listed separately.", 4)

        # ---- edit the draft and recheck
        d.scroll_to("1 · Inputs", 0.5)
        d.cap("Step 4 · Edit the draft right here, then evaluate again.", 1)
        box = pg.get_by_label(DRAFT_BOX)
        box.click()
        pg.keyboard.press("Control+End")
        pg.keyboard.type("\n\nOne limitation is that the study included only one course at one university, "
                         "so the results may not generalize.", delay=18)
        pg.keyboard.press("Control+Enter")
        d.pause(1.5)
        d.scroll_to("3 · Evaluate", 0.5)
        pg.get_by_role("button", name="Evaluate draft").click()
        d.model_wait("Checking the draft")
        d.scroll_to("4 · Results", 0.5)
        st = d.statuses()
        still = [k for k, v in st.items() if v != "Present"]
        d.cap(f"Rechecked with the added limitation sentence: R4 is now {st.get('R4')}. "
              + (f"Still to fix: {', '.join(still)}." if still else "Everything is Present."), 4)
        d.scroll_by(420, 5)

        # ---- case 3, with one check unselected
        d.scroll_to("Synthetic demo cases", 0.5)
        d.cap("Case 3 · failing draft, missing major requirements.", 1)
        if not pg.get_by_role("combobox").first.is_visible():
            pg.get_by_text("Synthetic demo cases").click()
        d.pause(0.5)
        pg.get_by_role("combobox").first.click()
        pg.get_by_role("option", name="3 - Failing / missing major requirements").click()
        pg.get_by_role("button", name="Swap in this draft only").click()
        d.pause(1.5)
        d.scroll_to("2 · Proposed checks", 0.3)
        d.scroll_by(250, 0.3)
        d.cap("Checks can be adjusted. R6 is unselected here, so it will be reported as Not evaluated.", 1.5)
        pg.get_by_text("R6 · ").first.click()
        d.pause(2)
        d.scroll_to("3 · Evaluate", 0.5)
        pg.get_by_role("button", name="Evaluate draft").click()
        d.model_wait("Checking the draft")
        d.scroll_to("4 · Results", 0.5)
        text, st = d.summary()
        d.cap(f"Case 3: {text}. Draft understanding: {d.draft_level()}, with the reason "
              "and a specific question shown.", 6)
        d.scroll_by(420, 0.5)
        d.cap(f"Word count (58 vs. 150–250, counted in Python): {st.get('W1')}. "
              f"Unselected R6: {st.get('R6')}.", 7)
        d.scroll_by(400, 0.5)
        d.cap("The tool reports Present / Missing / Needs review / Not evaluated. It does not predict grades.", 6)
        d.cap("", 1)

        video_path = pg.video.path()
        ctx.close()
        browser.close()
    raw = OUT / "readiness_demo_raw.webm"
    shutil.move(video_path, raw)
    shutil.rmtree(vid_dir, ignore_errors=True)
    (OUT / "readiness_demo_timeline.json").write_text(json.dumps({"model_waits_s": d.waits}, indent=1))
    print("wrote", raw, "waits:", [(round(a, 1), round(b, 1)) for a, b in d.waits])


if __name__ == "__main__":
    main()
