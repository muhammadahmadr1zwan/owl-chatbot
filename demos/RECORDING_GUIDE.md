# Recording the assignment-readiness demo

The demo must show a real Purdue GenAI run. If the service is not answering, the page shows a red
**Processing error**; do not record or edit around it, wait and try again.

## 1. Start the app

```powershell
cd C:\Users\Ahmad\owl-chatbot\readiness_app
python -m pip install -r requirements.txt   # first time only
python server.py
```

The terminal should print `AI checker: https://genai.rcac.purdue.edu/api · model llama3.3:70b`.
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
