"""
Records the ~30-second pitch video: problem card, a live check, the conflicting-limits case, closing card.
Every caption that states a result is read from the page at that moment. The model wait is cut and the
caption says how long it was. The voice-over is Windows text-to-speech (System.Speech).

  1. cd readiness_app && py server.py      (with GENAI_API_KEY in .env; /api/health must show ai_enabled)
  2. py experiments/record_pitch.py [--out PATH]
Writes demos/pitch_<date>.mp4 unless --out is given; never overwrites an existing file.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from datetime import date
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from record_conflict_demo import CAPTION_JS, ITEMS_JS, esc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "readiness"
CONFLICT = FIX / "instruction_conflicts" / "assignment_instructions_conflicting_limits.txt"
URL = "http://127.0.0.1:8000/"
W, H, ZOOM = 1920, 1080, 1.25

# (output seconds, voice-over)
SEGMENTS = [
    (5, "Before you submit, does your draft actually do everything the assignment asks?"),
    (10, "The Purdue OWL Academic Assistant checks each requirement: present, missing, or needs review, "
         "with a quote from your draft and one next step."),
    (10, "If the instructions contradict themselves, it shows both passages and tells you to ask your "
         "instructor, instead of guessing."),
    (5, "Exact word counts, findings quoted from your draft. A readiness check, not a grade."),
]

CARD = """<html><body style="margin:0;height:100vh;display:flex;align-items:center;justify-content:center;
background:#1b1b1b;color:#fff;font-family:Segoe UI,Arial,sans-serif;text-align:center">
<div style="max-width:1500px">{body}</div></body></html>"""

TITLE = CARD.format(body="""
<div style="font-size:40px;color:#cfb991;font-weight:600;margin-bottom:30px">Purdue OWL Academic Assistant</div>
<div style="font-size:72px;font-weight:700;line-height:1.2">Before you submit:<br>does your draft do everything<br>the assignment asks?</div>
<div style="font-size:32px;color:#bbb;margin-top:40px">Long instructions. Easy to miss a requirement.</div>""")

CLOSING = CARD.format(body="""
<div style="font-size:76px;font-weight:700">Purdue OWL Academic Assistant</div>
<div style="font-size:36px;color:#cfb991;margin:26px 0 40px">Check your draft against the assignment before you submit.</div>
<div style="font-size:30px;line-height:1.6">Exact word counts &nbsp;·&nbsp; Findings quoted from your draft &nbsp;·&nbsp; Conflicting limits flagged<br>
A readiness check, not a grade.</div>
<div style="font-size:28px;color:#bbb;margin-top:50px">Muhammad Ahmad Rizwan &nbsp;·&nbsp; Yassir Khalaf &nbsp;·&nbsp; Taemoor Hasan<br>
Faculty advisor: Dr. Suleyman Uslu<br>github.com/muhammadahmadr1zwan/owl-chatbot</div>""")

BADGE_JS = """(t) => { let b = document.getElementById('demo-badge'); if (!b) { b = document.createElement('div'); b.id = 'demo-badge';
  b.style.cssText = 'position:fixed;bottom:84px;left:18px;z-index:999999;pointer-events:none;background:rgba(142,111,62,.95);' +
  'color:#fff;border-radius:8px;padding:8px 14px;font:600 16px Segoe UI,Arial,sans-serif'; document.body.appendChild(b); }
  b.textContent = t; }"""


class Rec:
    def __init__(self, page):
        self.pg, self.t0, self.keeps, self.open = page, time.perf_counter(), [], None

    def now(self):
        return time.perf_counter() - self.t0

    def begin(self, seg):
        self.open = (seg, self.now())

    def end(self):
        seg, a = self.open
        self.keeps.append((seg, a, self.now()))
        self.open = None

    def cap(self, text, hold=0.0):
        self.pg.evaluate(CAPTION_JS, text)
        self.pg.wait_for_timeout(int(hold * 1000))

    def show(self, selector, block="center", hold=0.5):
        self.pg.evaluate("([s, b]) => document.querySelector(s).scrollIntoView({behavior: 'smooth', block: b})",
                         [selector, block])
        self.pg.wait_for_timeout(int(hold * 1000))

    def mark(self, selector, on=True):
        self.pg.evaluate("([s, on]) => { const e = document.querySelector(s); e.style.outline = on ? '4px solid #cfb991' : '';"
                         " e.style.outlineOffset = '6px'; }", [selector, on])

    def upload(self, key, path):
        self.pg.set_input_files(f"#{key}File", str(path))
        self.pg.wait_for_selector(f"#{key}ExtractedWrap:not([hidden])")

    def run_check(self):
        self.pg.click("#checkButton")
        self.pg.wait_for_function("() => document.querySelector('#checkButton').textContent.trim() === 'Check Assignment'",
                                  timeout=400_000, polling=250)
        return not self.pg.evaluate("() => document.querySelector('#progress').classList.contains('failed')")


def speak(text, seconds, wav):
    """Windows SAPI voice-over, faster until it fits the segment."""
    for rate in range(0, 6):
        ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              "try { $s.SelectVoice('Microsoft Zira Desktop') } catch {}; "
              f"$s.Rate = {rate}; $s.SetOutputToWaveFile('{wav}'); $s.Speak($env:PITCH_TEXT); $s.Dispose()")
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, env={**__import__("os").environ, "PITCH_TEXT": text})
        with wave.open(str(wav)) as w:
            length = w.getnframes() / w.getframerate()
        if length <= seconds - 0.4:
            return length
    raise RuntimeError(f"voice-over does not fit {seconds} s: {text}")


def record(tmp):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": W, "height": H}, record_video_dir=str(tmp),
                                  record_video_size={"width": W, "height": H})
        pg = ctx.new_page()
        r = Rec(pg)

        pg.set_content(TITLE)
        r.begin(0); pg.wait_for_timeout(5000); r.end()

        pg.goto(URL)
        pg.evaluate(f"document.documentElement.style.zoom = '{ZOOM}'")
        pg.wait_for_function("() => !document.querySelector('#checkerStatus').textContent.startsWith('Checking')")
        if not pg.evaluate("() => fetch('/api/health').then(r => r.json()).then(h => h.ai_enabled)"):
            raise RuntimeError("Purdue GenAI is not configured; the pitch needs a live run.")
        model = pg.evaluate("() => fetch('/api/health').then(r => r.json()).then(h => h.model)")
        pg.evaluate(BADGE_JS, f"Live run · Purdue GenAI ({model}) · {date.today():%b %d, %Y} · synthetic assignment and draft")

        r.begin(1)
        r.show("#instructionsUpload", "start", 0.3)
        r.cap("1. Upload the assignment instructions")
        r.upload("instructions", FIX / "assignment_instructions.txt")
        r.pg.wait_for_timeout(1200)
        r.show("#draftUpload", "start", 0.3)
        r.cap("2. Upload your draft")
        r.upload("draft", FIX / "draft_2_okay.txt")
        r.pg.wait_for_timeout(1200)
        r.show("#checkButton", hold=0.3)
        r.mark("#checkButton")
        r.cap("3. Check Assignment", 1.0)
        r.mark("#checkButton", False)
        r.end()

        wait_start = time.perf_counter()
        for attempt in range(4):
            if r.run_check():
                break
            print("model request failed, retrying in 20 s:", pg.inner_text("#progress"))
            pg.wait_for_timeout(20_000)
        else:
            raise RuntimeError("Purdue GenAI kept failing; no live result to record.")
        waited = round(time.perf_counter() - wait_start)

        r.begin(1)
        r.cap("")
        r.show(".results-panel", "start", 0.6)
        r.cap(f"Results: {esc(pg.inner_text('#results .run-summary h3'))} &nbsp;(model wait of {waited} s cut)", 2.2)
        items = pg.evaluate(ITEMS_JS)
        quoted = next((i for i in items if i["status"] == "Present" and "“" in i["text"]), None)
        gap = next((i for i in items if i["status"] in ("Missing", "Needs review")), None)
        for item, label in ((quoted, "quoted from the draft"), (gap, "with a next step")):
            if item:
                r.show(item["sel"], hold=0.5)
                r.mark(item["sel"])
                r.cap(f"{esc(item['status'])}: {esc(item['requirement'])}, {label}", 2.6)
                r.mark(item["sel"], False)
        r.end()

        pg.click("#resetButton")
        pg.uncheck("#checkContent")
        pg.evaluate(BADGE_JS, "Word Count only · computed in Python, no model call · synthetic assignment and draft")
        r.begin(2)
        r.cap("")
        r.show("#instructionsUpload", "start", 0.3)
        r.upload("instructions", CONFLICT)
        r.upload("draft", FIX / "draft_2_okay.txt")
        r.show("#instructionsExtractedWrap", hold=0.3)
        pg.evaluate("() => { const t = document.querySelector('#instructionsExtracted'); t.scrollTop = t.scrollHeight; }")
        r.mark("#instructionsExtracted")
        r.cap("Instructions that contradict: 150–250 words, and “at least 300 words”", 2.6)
        r.mark("#instructionsExtracted", False)
        r.cap("")
        r.show("#checkButton", hold=0.3)
        if not r.run_check():
            raise RuntimeError("Word-count-only check failed: " + pg.inner_text("#progress"))
        r.show("#results .instruction-issues", "center", 0.6)
        r.mark("#results .instruction-issues")
        r.cap("Both passages quoted. Next step: ask your instructor. The app does not pick a limit.", 3.6)
        r.end()

        pg.set_content(CLOSING)
        r.begin(3); pg.wait_for_timeout(5000); r.end()
        video = pg.video.path()
        ctx.close()
        browser.close()
    return Path(video), r.keeps, waited, model


def encode(raw, keeps, voices, out):
    parts, filters = [], []
    for seg, (seconds, _) in enumerate(SEGMENTS):
        spans = [(a, b) for s, a, b in keeps if s == seg]
        factor = seconds / sum(b - a for a, b in spans)
        for a, b in spans:
            filters.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=(PTS-STARTPTS)*{factor:.5f}[v{len(parts)}]")
            parts.append(len(parts))
    filters.append("".join(f"[v{i}]" for i in parts) + f"concat=n={len(parts)}:v=1:a=0,fps=30[vout]")
    start, inputs = 0, []
    for i, (seconds, _) in enumerate(SEGMENTS):
        inputs += ["-i", str(voices[i])]
        ms = int((start + 0.25) * 1000)
        filters.append(f"[{i + 1}:a]adelay={ms}|{ms}[a{i}]")
        start += seconds
    filters.append("".join(f"[a{i}]" for i in range(len(SEGMENTS)))
                   + f"amix=inputs={len(SEGMENTS)}:normalize=0,apad,atrim=0:{start}[aout]")
    ffmpeg = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(raw), *inputs, "-filter_complex", ";".join(filters),
                    "-map", "[vout]", "-map", "[aout]", "-t", str(start), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)],
                   check=True)


def main():
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "demos" / f"pitch_{date.today()}.mp4"
    if out.exists():
        raise SystemExit(f"{out} exists; choose another name with --out.")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="owl_pitch_"))
    voices = []
    for i, (seconds, text) in enumerate(SEGMENTS):
        wav = tmp / f"voice{i}.wav"
        speak(text, seconds, wav)
        voices.append(wav)
    raw, keeps, waited, model = record(tmp / "video")
    encode(raw, keeps, voices, out)
    out.with_suffix(".json").write_text(json.dumps({"model": model, "model_wait_cut_s": waited, "kept_raw_spans": keeps,
                                                    "voice_over": [t for _, t in SEGMENTS]}, indent=1))
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", out, "| model wait cut:", waited, "s")


if __name__ == "__main__":
    main()
