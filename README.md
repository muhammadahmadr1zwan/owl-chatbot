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

```bash
cd readiness_app
pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:8000/

On Windows PowerShell, from the repository root:

```powershell
py -m pip install -r readiness_app\requirements.txt
notepad .env        # add GENAI_API_KEY=your-key-here, save, close
cd readiness_app
py server.py
```

Without a key, the app still runs: word count and instruction issues are real, content items are marked Needs review, and the page says no AI model was called.

Offline tests (no API calls): `python -m unittest tests.test_readiness_app -v` from the repository root. `tests/test_readiness.py` covers the legacy prototype and needs `legacy/owl-chatbot/requirements.txt`.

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
| `docs/project_log.md` | Running record of what was built, why, and what was tested |
| `docs/meetings/` | Meeting scripts and handoffs |
| `legacy/owl-chatbot/` | Original OWL chatbot, and the earlier Streamlit readiness prototype |
| `docs/images/` | The screenshots above |

## Limits

- Scanned PDFs are rejected. There is no OCR.
- Organization, citations, academic tone, and the second-reviewer mode are disabled.
- Model judgments still need a human look. On the weak example draft, the model marked "feedback helps students" as Present for the findings requirement.
- Purdue GenAI was intermittently slow during testing. Requests are limited to 75 seconds and retried once.
