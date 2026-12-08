# Purdue OWL Academic Assistant

Assignment readiness checker for Purdue writing courses. A student uploads the assignment instructions and a draft. The app sends them to Purdue GenAI and returns a short result for each explicit requirement: **Present**, **Missing**, or **Needs review**, with a quote from the draft and one next step. It does not predict a grade.

**Demo video (October 27, 2026):** [assignment readiness demo](https://purdue0-my.sharepoint.com/:v:/g/personal/rizwan0_purdue_edu/IQDtKE2grRWhRLjg1TTr9-hsAYPda7GJBOJk1ygxBh5ts7E?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=4IQ7xb)

The original OWL chatbot is unchanged and still in this repository, under [`legacy/owl-chatbot`](legacy/owl-chatbot).

## Screenshots

Instructions and a draft uploaded. The extracted text can be corrected before checking.

![Instructions and draft](docs/images/01-inputs.png)

Word count and required content are on. Organization, citations, and academic tone are disabled until they have a tested prompt.

![Selected checks](docs/images/02-checks.png)

Live result from Purdue GenAI (`llama3.3:70b`, 19.3 s) on the synthetic "okay" draft. The draft mentions one course at one university but never calls that a limitation, so the limitation is Missing. Word count is calculated in Python.

![Results](docs/images/03-results.png)

After adding an explicit limitation sentence and checking again, that item changes from Missing to Present. These are the model's own words from the October 27 run.

![Recheck](docs/images/04-recheck.png)

Instructions that state two word limits for the same submission that cannot both be met get an **Instruction issues** box. It quotes both passages and suggests asking the instructor, and word count is marked Needs review instead of being judged against one of the limits. The screenshot below is a local run without the AI connection (November 17, 2026), so the content items under it are placeholders.

![Instruction issues](docs/images/05-instruction-issues-local.png)

## Run it

Python 3.10+. Put your Purdue GenAI key in a `.env` file at the repository root (this file is gitignored; never commit it):

```
GENAI_API_KEY=your-key-here
```

Windows PowerShell, from the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r readiness_app\requirements.txt
notepad .env        # add GENAI_API_KEY=your-key-here, save, close
cd readiness_app
py server.py
```

macOS / Linux, from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r readiness_app/requirements.txt
printf 'GENAI_API_KEY=your-key-here\n' > .env
cd readiness_app
python3 server.py
```

Open http://127.0.0.1:8000/. Stop the server with Ctrl+C.

The server must be started from `readiness_app` (or as `py readiness_app\server.py`); `py server.py` from the repository root fails with "can't open file". If PowerShell blocks `Activate.ps1`, skip the venv lines and install with `py -m pip install --user -r readiness_app\requirements.txt`.

Without a key, the app still runs: word count and instruction issues are real, content items are marked Needs review, and the page says no AI model was called.

### Startup messages

The terminal and the status line on the page say why the AI checker is not available:

| Message | What to do |
|---|---|
| No GENAI_API_KEY found in the .env file in the repository root. | Create `.env` next to `README.md` with `GENAI_API_KEY=...`. UTF-8, UTF-8 with BOM, and UTF-16 (Notepad / `echo >` in PowerShell) are all read. |
| Purdue GenAI rejected the API key (HTTP 401). | The key is wrong or revoked. Create a new one at genai.rcac.purdue.edu. |
| Could not reach Purdue GenAI (...). | No network or VPN problem. Fix the connection, then restart the server. |
| None of the preferred models is available to this key. | Set `OWL_AI_MODEL` to an id listed at `https://genai.rcac.purdue.edu/api/models`. |
| Port 8000 is already in use or blocked. | Close the other server window, or `$env:PORT="8001"; py server.py` (macOS/Linux: `PORT=8001 python3 server.py`). |
| Processing error: Model request failed after 2 attempts (TimeoutError). | Purdue GenAI accepted the connection but did not answer in time. Wait and check again. No results are invented. |

### Tests and evaluations

From the repository root:

```powershell
py -m unittest tests.test_readiness_app -v              # current app, offline, no API calls (28 tests)
py -m unittest discover -s tests                         # all 52; first: py -m pip install -r legacy\owl-chatbot\requirements.txt
py experiments\run_edge_cases.py --name edge_cases_DATE  # needs the server running
py experiments\run_instruction_conflict_cases.py --name instruction_conflict_cases_DATE
py experiments\run_web_app_cases.py --name web_app_cases_DATE   # live model only if the server has a key
py experiments\run_browser_check.py --name browser_check_DATE   # needs: py -m pip install playwright; py -m playwright install chromium
```

`tests/test_readiness_app.py` covers the current app. `tests/test_readiness.py` covers the legacy Streamlit prototype and fails to import without the legacy requirements (`openai`). The offline tests check the code; they do not show that the live Purdue GenAI connection works.

To use a different model, set `OWL_AI_MODEL` to an id from `https://genai.rcac.purdue.edu/api/models` and restart. If it is unset, the server uses the first available model in `PREFERRED_MODELS` in `readiness_app/server.py` (currently `llama3.3:70b`). The page shows which model is connected.

## What the checker does

- **Word count** is computed in Python, and only against a limit the instructions actually state. No limit means "Not evaluated".
- **Conflicting word limits** (checked with Word Count): if two mandatory limits for the whole submission cannot both be met, for example "Write 500–600 words" and "The same submission must be at least 800 words", both passages are shown under Instruction issues and length is Needs review. A separate minimum and maximum are combined into one range. Limits for a named part (abstract, introduction, main text, each entry, and so on) and recommended lengths are listed but not judged. If one limit explicitly replaces another ("Correction: ... instead"), the later limit is used and both passages are shown. If the instructions mention a replacement without saying which limit it is, or the limits may belong to different drafts, the result says "Word limit needs clarification" rather than claiming a conflict. Only word limits are checked; other contradictions are not detected. The web app has no rubric field, so both limits must be in the instructions text. Cases and saved results: `fixtures/readiness/instruction_conflicts/cases.json`, `experiments/output/instruction_conflict_cases.md`.
- **Required content** goes to Purdue GenAI with the prompt `SYSTEM_PROMPT` in `readiness_app/server.py`. One call per check.
- A Present finding must quote the draft word for word, and the requirement must quote the instructions. If either quote is missing, the result is downgraded to Needs review. A quote that exists does not by itself prove the judgment.
- A requirement to state something counts only when the draft states it. Mentioning a small sample or a single course is not treated as stating a limitation.
- If the model request fails, the page shows a processing error and does not substitute sample results.

## Layout

| Path | What it is |
|---|---|
| `readiness_app/` | Current checker (the October 27 demo) |
| `fixtures/readiness/` | Synthetic assignment, three drafts, and the expected findings written before the live runs |
| `experiments/output/web_app_cases.md` | What the model actually returned on October 27 |
| `experiments/output/instruction_conflict_cases.md` | Conflicting-limit cases run through the app on November 17 (local only, no model) |
| `experiments/output/*_2026-12-08_*` | December 8 runs: live model runs, local conflict, edge-case and browser checks. File names say live, local, or timeout |
| `docs/report/` | Final report (DOCX, PDF) and the script that builds it |
| `docs/final_handoff.md` | Submission status, commands, and remaining tasks |
| `docs/project_log.md` | Running record of what was built, why, and what was tested |
| `docs/meetings/` | Meeting scripts and handoffs |
| `legacy/owl-chatbot/` | Original OWL chatbot, and the earlier Streamlit readiness prototype |
| `docs/images/` | The screenshots above |

## Limits

- Scanned PDFs are rejected. There is no OCR.
- Organization, citations, academic tone, and the second-reviewer mode are disabled.
- Model judgments still need a human look. On the weak example draft, the model marked "feedback helps students" as Present for the findings requirement.
- Purdue GenAI was intermittently slow during testing. Requests are limited to 75 seconds and retried once. On December 8, 2026, `/models` answered in under a second while chat requests timed out for about 20 minutes.
- Model judgments vary between runs on the same draft. The evaluation set is five small synthetic drafts, not real student work.
