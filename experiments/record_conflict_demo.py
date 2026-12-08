"""
Records the revised demo for readiness_app/: an ordinary readiness check, then the conflicting-word-limit case.
Only the browser page is captured. Captions are an overlay added by this script, not app UI, and every caption
that states a result is read from the page at that moment.

  1. cd readiness_app && python server.py
  2. python experiments/record_conflict_demo.py              # live Purdue GenAI run (stops if no model is configured)
     python experiments/record_conflict_demo.py --local-only # no model: every caption says LOCAL-ONLY
Writes demos/assignment_readiness_instruction_conflicts.mp4 (live) or
demos/assignment_readiness_instruction_conflicts_LOCAL_ONLY.mp4, plus the raw .webm and a timeline .json.
Model waits longer than 3 s are sped up 6x and labeled "Processing wait shortened" in the MP4.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "readiness"
OUT = ROOT / "demos"
URL = "http://127.0.0.1:8000/"
W, H, ZOOM, SPEED = 1920, 1080, 1.25, 6
LIMITATION_SENTENCE = ("One limitation is that the study included only one course at one university, "
                       "so the results may not generalize.")
CONFLICT = FIX / "instruction_conflicts" / "assignment_instructions_conflicting_limits.txt"

CAPTION_JS = """(t) => {
  let el = document.getElementById('demo-caption');
  if (!el) {
    el = document.createElement('div'); el.id = 'demo-caption';
    el.style.cssText = 'position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:999999;pointer-events:none;' +
      'background:rgba(20,20,20,0.92);color:#fff;border:2px solid #cfb991;border-radius:10px;padding:12px 22px;' +
      'font:600 19px Segoe UI,Arial,sans-serif;max-width:1350px;text-align:center;box-shadow:0 4px 18px rgba(0,0,0,.35)';
    document.body.appendChild(el);
  }
  el.innerHTML = t;
  el.style.display = t ? 'block' : 'none';
}"""

ITEMS_JS = """() => { let n = 0; return [...document.querySelectorAll('#results .result-card')].flatMap(card => {
  const status = card.querySelector('h3').textContent.replace(/\\s*\\(\\d+\\)$/, '');
  return [...card.querySelectorAll('.result-item')].map(it => { it.dataset.demo = 'r' + (++n); return {
    status, requirement: it.querySelector('strong').textContent,
    text: it.innerText, changed: (it.querySelector('.comparison') || {}).textContent || '', sel: `[data-demo="r${n}"]`}; });
}); }"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Demo:
    def __init__(self, page, tag):
        self.pg, self.tag, self.t0, self.waits = page, tag, time.perf_counter(), []

    def cap(self, text, hold=0.0):
        self.pg.evaluate(CAPTION_JS, f'<span style="color:#cfb991">{self.tag} · </span>{text}' if text else '')
        self.pg.wait_for_timeout(int(hold * 1000))

    def show(self, selector, block="center", hold=1.0):
        self.pg.evaluate("([s, b]) => document.querySelector(s).scrollIntoView({behavior: 'smooth', block: b})", [selector, block])
        self.pg.wait_for_timeout(int(hold * 1000))

    def mark(self, selector, on=True):
        self.pg.evaluate("([s, on]) => { const e = document.querySelector(s); e.style.outline = on ? '4px solid #cfb991' : '';"
                         " e.style.outlineOffset = '6px'; }", [selector, on])

    def point(self, selector, text, hold):
        self.show(selector, hold=0.4)
        self.mark(selector)
        self.cap(text, hold)
        self.mark(selector, False)

    def check(self):
        self.show("#checkButton", hold=0.6)
        start = time.perf_counter() - self.t0
        self.pg.click("#checkButton")
        self.pg.wait_for_function("() => document.querySelector('#checkButton').textContent.trim() === 'Check Assignment'",
                                  timeout=400_000, polling=250)
        end = time.perf_counter() - self.t0
        if end - start > 3:
            self.waits.append((start + 0.6, end))
        if self.pg.evaluate("() => document.querySelector('#progress').classList.contains('failed')"):
            raise RuntimeError("Processing error during recording: " + self.pg.inner_text("#progress"))
        self.pg.wait_for_timeout(500)

    def items(self):
        return self.pg.evaluate(ITEMS_JS)

    def upload(self, key, path):
        self.pg.set_input_files(f"#{key}File", str(path))
        self.pg.wait_for_selector(f"#{key}ExtractedWrap:not([hidden])")


def encode(raw, mp4, waits):
    font = next((f for f in ("C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
                 if Path(f).exists()), None)
    segments, t = [], 0.0
    for a, b in waits:
        segments += [(t, a, False), (a, b, True)]
        t = b
    segments.append((t, None, False))
    parts = []
    for i, (a, b, fast) in enumerate(segments):
        chain = f"[0:v]trim=start={a}" + (f":end={b}" if b is not None else "") + ",setpts=PTS-STARTPTS"
        if fast:
            label = f"Processing wait shortened (actual wait {round(b - a)} s)"
            chain += f",setpts=PTS/{SPEED}" + (f",drawtext=fontfile='{font.replace(':', chr(92) + ':')}':text='{label}':"
                                               "x=w-tw-40:y=40:fontsize=34:fontcolor=white:box=1:boxcolor=0x8E6F3E@0.95:boxborderw=14"
                                               if font else "")
        parts.append(chain + f"[v{i}]")
    graph = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[out]"
    ffmpeg = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(raw), "-filter_complex", graph, "-map", "[out]",
                    "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
                    "-movflags", "+faststart", str(mp4)], check=True)


def main():
    local_only = "--local-only" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    name = "assignment_readiness_instruction_conflicts" + ("_LOCAL_ONLY" if local_only else "")
    vid_dir = OUT / "_video_tmp"
    shutil.rmtree(vid_dir, ignore_errors=True)
    with sync_playwright() as p:
        chrome = shutil.which("google-chrome")
        browser = p.chromium.launch(**({"executable_path": chrome} if chrome and not Path(p.chromium.executable_path).exists() else {}))
        ctx = browser.new_context(viewport={"width": W, "height": H}, record_video_dir=str(vid_dir),
                                  record_video_size={"width": W, "height": H})
        pg = ctx.new_page()
        pg.goto(URL)
        pg.evaluate(f"document.documentElement.style.zoom = '{ZOOM}'")
        pg.wait_for_function("() => !document.querySelector('#checkerStatus').textContent.startsWith('Checking')")
        status_line = pg.inner_text("#checkerStatus")
        live = pg.evaluate("() => fetch('/api/health').then(r => r.json()).then(h => h.ai_enabled)")
        if live == local_only:
            raise RuntimeError(f"Checker status is '{status_line}'. Use --local-only only when no model is configured.")
        d = Demo(pg, "DEMO NOTE" if live else "LOCAL-ONLY RUN, NO AI MODEL CALLED")

        d.cap("Assignment readiness: does a student draft meet the assignment's explicit requirements? "
              + ("This is a live run through Purdue GenAI." if live else
                 "This recording has no Purdue GenAI key, so content items are placeholders; word count and instruction issues are computed in Python.")
              + " The assignment and draft are synthetic.", 8)

        # Part 1: ordinary case
        d.show("#instructionsUpload", "start", 0.4)
        d.cap("Part 1, the ordinary task. Upload the assignment instructions: assignment_instructions.txt.", 1)
        d.upload("instructions", FIX / "assignment_instructions.txt")
        d.show("#instructionsExtractedWrap", hold=0.4)
        d.cap("Extracted text is editable. Note the 150–250 word limit and the five required elements, including a limitation.", 6)
        d.show("#draftUpload", "start", 0.4)
        d.cap("Upload the student draft: draft_2_okay.txt. It mentions one course at one university but never calls that a limitation.", 1)
        d.upload("draft", FIX / "draft_2_okay.txt")
        d.show("#draftExtractedWrap", hold=0.4)
        d.cap("Both inputs are read.", 2)
        d.point("#checkWordCount", "Selected checks: Word Count (Python) and Required Content (Purdue GenAI). "
                "Organization, Citations and Academic Tone are disabled: no tested prompt yet.", 6)
        d.point("#checkerStatus", "Checker status: " + esc(status_line), 4)
        d.cap("Click Check Assignment.", 1)
        d.check()
        d.cap("", 0)
        d.show(".results-panel", "start", 0.6)
        d.cap("Result counts: " + esc(pg.inner_text("#results .run-summary h3")) + ".", 4)
        res = d.items()
        wc = next(r for r in res if r["requirement"] in ("Meet the word limit", "Word count"))
        detail = [line for line in wc["text"].splitlines() if line.strip()][1:2]
        d.point(wc["sel"], f"Word count, computed in Python: {wc['status']}. " + esc(" ".join(detail)), 5)
        limit = next((r for r in res if "limitation" in r["requirement"].lower()), None)
        if limit and live:
            d.point(limit["sel"], f"Limitation: {limit['status']}. Facts that only imply a weakness do not count as a stated limitation.", 7)
            d.show("#draftExtractedWrap", "center", 0.4)
            d.cap("Revise: add one explicit limitation sentence, then check again.", 1)
            pg.locator("#draftExtracted").click()
            pg.keyboard.press("Control+End")
            pg.keyboard.type("\n\n" + LIMITATION_SENTENCE, delay=12)
            d.point("#resultNotice", "Earlier results are marked outdated as soon as the draft changes.", 3)
            d.check()
            d.cap("", 0)
            limit2 = next((r for r in d.items() if "limitation" in r["requirement"].lower()), None)
            if limit2:
                d.point(limit2["sel"], f"After the revision the limitation is {limit2['status']}"
                        + (f" ({esc(limit2['changed'])})." if limit2["changed"] else "."), 6)
        elif limit:
            d.point(limit["sel"], f"Without a model, the limitation stays {limit['status']}: the app does not guess content results. "
                    "The live version of this step is the saved October 27 run.", 7)

        # Part 2: conflicting limits
        pg.click("#resetButton")
        d.show("#instructionsUpload", "start", 0.4)
        d.cap("Part 2, the tricky case: instructions that contradict themselves. "
              "Upload assignment_instructions_conflicting_limits.txt and the same draft.", 1)
        d.upload("instructions", CONFLICT)
        d.upload("draft", FIX / "draft_2_okay.txt")
        d.show("#instructionsExtractedWrap", hold=0.4)
        pg.evaluate("() => { const t = document.querySelector('#instructionsExtracted'); t.scrollTop = t.scrollHeight; }")
        d.cap("Same assignment, plus one added line: “the same summary must be at least 300 words”. "
              "That cannot be met together with 150–250 words.", 7)
        d.check()
        d.cap("", 0)
        d.show(".results-panel", "start", 0.6)
        d.point("#results .instruction-issues", "Instruction issues: both source passages, quoted exactly, one explanation, "
                "and the next step is to ask the instructor. The app does not pick one limit.", 9)
        res = d.items()
        wc = next(r for r in res if r["requirement"] == "Meet the word limit")
        d.point(wc["sel"], f"Word count still shows the computed count, but compliance is {wc['status']}.", 6)
        other = next((r for r in res if "limitation" in r["requirement"].lower()), None)
        if other:
            d.point(other["sel"], f"Unrelated checks still run: the limitation item is {other['status']}"
                    + ("." if live else " (local placeholder; with Purdue GenAI it is judged by the model)."), 6)

        d.show(".results-panel", "start", 0.4)
        d.cap("Detected: explicit word limits for the whole submission that cannot both be met. Not reported as a conflict: "
              "a minimum plus a maximum, limits for separate sections, recommendations, explicit replacements.", 9)
        d.cap("Not yet covered: other requirement types (citations, deadlines, formats), limits within one section, "
              "and a separate rubric field (the web app has none, so both limits go in the instructions). "
              "Model judgments still need human review.", 7)
        d.cap("", 1)
        video_path = pg.video.path()
        ctx.close()
        browser.close()
    raw = OUT / f"{name}_raw.webm"
    shutil.move(video_path, raw)
    shutil.rmtree(vid_dir, ignore_errors=True)
    (OUT / f"{name}_timeline.json").write_text(json.dumps({"live": live, "checker_status": status_line,
                                                           "model_waits_s": d.waits}, indent=1))
    encode(raw, OUT / f"{name}.mp4", d.waits)
    print("wrote", OUT / f"{name}.mp4", "waits:", [(round(a, 1), round(b, 1)) for a, b in d.waits])


if __name__ == "__main__":
    main()
