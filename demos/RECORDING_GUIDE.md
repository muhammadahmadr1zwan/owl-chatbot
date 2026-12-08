# Recording the assignment-readiness demo

The demo must show a real Purdue GenAI run. If the service is not answering, the page shows a red
**Processing error**; do not record or edit around it, wait and try again.

## 1. Start the app

```powershell
cd <your clone of the repository>\readiness_app
py -m pip install -r requirements.txt   # first time only
py server.py
```

The terminal should print `AI checker: https://genai.rcac.purdue.edu/api - model llama3.3:70b`.
If it prints `AI checker: not available`, the line above it says why (see "Startup messages" in the repository README).
Open http://127.0.0.1:8000/ and confirm the green line above **Check Assignment** names the model.
Never show the terminal or `.env` on screen.

## 2a. Automatic recording (preferred)

With the server running, from the repository root:

```powershell
python experiments/record_web_app_demo.py    # drives the page, about 3-4 minutes, live model calls
python experiments/encode_web_app_demo.py    # writes demos/assignment_readiness_demo.mp4
```

The recorder stops with an error instead of producing a video if the model call fails.
Model waits are sped up in the MP4 and labeled "Processing wait shortened".

## 2b. Manual recording (Windows)

Use **Snipping Tool → Record** (Win + Shift + R), select only the browser page area; or Xbox Game Bar
(Win + G) with only the browser window focused. Close other tabs first. Zoom the page to 125% (Ctrl + +).

| Time | Do | Say |
|---|---|---|
| 0:00 | Show the empty page. | "This is our assignment-readiness checker. It checks a draft against the assignment's explicit requirements using Purdue GenAI. The example is synthetic." |
| 0:15 | Instructions → Upload file → `fixtures/readiness/assignment_instructions.txt`. Scroll through the extracted text. | "Instructions are uploaded or pasted; the extracted text can be corrected. Note the 150–250 word limit and five required elements." |
| 0:30 | Student Draft → Upload file → `fixtures/readiness/draft_2_okay.txt`. | "This draft mentions one course at one university but never calls it a limitation." |
| 0:45 | Scroll to section 4. Point at Word Count and Required Content, the disabled checks, and the green checker line. | "Word count is computed in Python. Content goes to the model shown here. Checks without a tested prompt are disabled." |
| 1:00 | Click **Check Assignment**. Wait (10–30 s; cut the wait and add the text "Processing wait shortened" if you edit). | "The instructions and draft are now sent to Purdue GenAI." |
| 1:20 | Read the summary and counts at the top of Results. Point at the provenance line. | "This came back from the live model; every quote was checked against the draft." |
| 1:45 | Point at one Present item and its quote, then at the limitation item. | "Present items show a quote that exists in the draft. The limitation is not counted because the draft only implies it." |
| 2:15 | In the draft's extracted-text box, add: "One limitation is that the study included only one course at one university, so the results may not generalize." Show the outdated notice, click **Check Assignment** again. | "After revising, results are marked outdated; we check again." |
| 2:35 | Point at the changed status. | Read the actual new status as shown. |
| 2:45 | — | "Current limits: one checker call per run, no OCR, disabled checks and second reviewer not available yet. Next we test on real course assignments." |

Say only what the screen actually shows; if a status differs from the script, describe the real one.

## Revised demo: ordinary case, then conflicting instructions (2–3 minutes)

Requested by Dr. Uslu on November 3: start with an ordinary student task, then show a tricky case. Needs your own Purdue GenAI key in `.env`.

Automatic (preferred), with the server running, from the repository root:

```powershell
py -m pip install playwright imageio-ffmpeg
py -m playwright install chromium ffmpeg
py experiments/record_conflict_demo.py
```

It writes `demos/assignment_readiness_instruction_conflicts.mp4` and stops with an error, producing no video, if the model call fails.
Model waits over 3 s are sped up 6× and labeled "Processing wait shortened (actual wait N s)". Watch the MP4 once before sharing it.

Manual, same recording tools as above:

| Time | Do | Say |
|---|---|---|
| 0:00 | Empty page; point at the green checker line. | "Same checker as last time, live on Purdue GenAI. First an ordinary student task, then a tricky one. Examples are synthetic." |
| 0:10 | Instructions → Upload file → `fixtures/readiness/assignment_instructions.txt`; Student Draft → Upload file → `fixtures/readiness/draft_2_okay.txt`. | "A 150–250 word summary with five required elements. This draft never states a limitation." |
| 0:30 | Click **Check Assignment**. | "Word count is computed in Python; required content goes to the model." |
| 0:50 | Point at **Meet the word limit** and the limitation item. | Read the real statuses. October 27 result: 155 words Present; Limitation statement Missing. |
| 1:10 | Add the limitation sentence (see the table above) to the draft's extracted text; **Check Assignment**. | Read the real change. October 27 result: "Changed: Missing → Present". |
| 1:30 | **Start Over**. Instructions → `fixtures/readiness/instruction_conflicts/assignment_instructions_conflicting_limits.txt`; draft → `draft_2_okay.txt`. Scroll the extracted instructions to the last line. | "Same assignment, one added line: the same summary must be at least 300 words. That can't be met together with 150–250." |
| 1:50 | **Check Assignment**. Point at **Instruction issues (1)** → **Conflicting word limits**. | "Both passages are quoted exactly, with one explanation and one action: ask the instructor. It doesn't pick a limit." |
| 2:10 | Point at **Meet the word limit** (Needs review, 155 words) and the limitation item. | "The count is still shown, but compliance waits for clarification. Unrelated checks still run." |
| 2:25 | — | "It only checks word limits for the whole submission. Section limits, recommendations and explicit replacements are not called conflicts. Other contradictions are future work." |
