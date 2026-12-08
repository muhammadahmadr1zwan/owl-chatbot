# Purdue OWL Assignment Readiness Checker

## Run locally

Requires Python 3.10+.

```bash
python -m pip install -r requirements.txt
python server.py
```

Run these from this `readiness_app` folder (on Windows use `py` instead of `python`). The repository README has full Windows PowerShell and macOS/Linux setup and a table of startup messages.

Open **http://127.0.0.1:8000/** in your browser. Do not open `index.html` by double-clicking it: the web page needs the local Python server.

### Working without an AI key

- Paste or upload TXT, text-based PDF, or DOCX for instructions and student draft.
- Inspect/edit the extracted text, select checks, and run the evaluation.
- Word-count checks produce actual results for supported min/max/range instructions.
- Two mandatory whole-submission word limits that cannot both be met are shown under **Instruction issues** with both passages; word count is then Needs review. See the repository README for which wordings are and are not treated as a conflict.
- Content requirements are separated heuristically and marked **Needs review**, NOT falsely labeled Present/Missing.
- Compare changed statuses when revising inputs and checking again; results are marked outdated after edits.
- Image-only PDFs are not OCRed. Upload text-based files instead.

### AI checker (Purdue GenAI)

The server uses the same Purdue GenAI configuration as the rest of this repository. Put your key in the repository's `.env` file (gitignored) and restart the server:

```
GENAI_API_KEY=your-key-here
```

- **Endpoint:** `https://genai.rcac.purdue.edu/api` (OpenAI-compatible `/chat/completions`). Override with `OWL_AI_BASE_URL`.
- **Model:** set `OWL_AI_MODEL` (or `CHECKER_MODEL`) to any ID listed by `/api/models`. If neither is set, the server picks the first accessible ID from `PREFERRED_MODELS` in `server.py` (currently `llama3.3:70b`). The model in use is printed at startup and shown in the page.
- **Key:** `OWL_AI_API_KEY` overrides `GENAI_API_KEY`. It is read only by the server and never sent to the browser.

The prompt is `SYSTEM_PROMPT` in `server.py`. Requests time out after 75 s and are retried once. If the model fails, the page shows a red **Processing error** and no content results; nothing is substituted. Drafts are sent to Purdue GenAI, so only use text you are permitted to send.

Only **Word Count** (Python) and **Required Content** (model) are enabled. Organization, Citations, Academic Tone and the Detailed mode have no tested prompt yet and are disabled in the page.

**Model claims are not assumed accurate.** A Present result must include a quote found verbatim in the student's draft (ignoring whitespace). Results with unverified quotes are downgraded to Needs review. Each requirement must also quote the instructions verbatim; untraceable requirements are downgraded to Needs review. An existing quote alone does not prove semantic correctness. The provided Muhammad evidence gate is kept intact and imported by the server. The separate second model/reviewer is **not** implemented, so the Detailed mode is disabled.

## Files

- `index.html`, `style.css`, `OwlUI.js`: browser frontend
- `server.py`: local HTTP server, extraction, exact checks and optional model adapter
- `Muhammad_Evidence_Guard.py`: teammate's original evidence validation
- `requirements.txt`: PDF and DOCX extraction libraries

## Limits

This is a working local MVP, not a fully validated grading product. Word count and requirement detection are limited; model responses require human review. Recheck comparisons work while the browser page stays open and are not stored persistently.
