# Assignment readiness: technical checklist (as of 2026-10-19)

This checklist describes the earlier Streamlit prototype, now in `legacy/owl-chatbot/`. The app demonstrated on October 27 is `readiness_app/`; see the repository README.

| Area | Status | Notes |
|---|---|---|
| Input handling | Done | TXT/PDF upload or paste, editable extracted-text preview, 40,000-char limit. Scanned, encrypted, and empty PDFs get clear messages. No OCR. |
| Requirement extraction | Done | The model lists only explicit requirements, each with a source quote. Rubric criteria not already in the instructions are added. Users confirm checks with checkboxes. |
| Checker integration | Done | Purdue GenAI (`https://genai.rcac.purdue.edu/api`). The model is discovered via `/api/models`, with a `CHECKER_MODEL` override. 75 s timeout, one retry. JSON output is validated, with one corrective retry. |
| Exact checks | Done | Word count is computed in Python (`str.split()`). The limit comes only from explicit wording. Vague or conflicting limits are flagged as unclear. |
| Evidence validation | Done | Instruction and draft quotes must appear verbatim (whitespace and curly quotes normalized, at least 3 words). An unverified quote can never support "Present". |
| Understanding messages | Done | Clear / Needs clarification / Unable to evaluate, with a reason and questions. No confidence percentages. |
| Results interface | Done | Status summary, evidence table, required fixes, optional suggestions. Unselected checks are shown as Not evaluated. |
| Rechecking | Done | Any edit to the inputs or check selection marks the checks or results Outdated until they are rerun. |
| Three-case evaluation | Done | Expected findings were written before the live runs (`fixtures/readiness/expected_findings.json`). First run: 17/18 matched; the rubric's APA criterion was not extracted, and a vague sentence in the failing draft was accepted as findings. Two general prompt rules were added (read every rubric criterion; vague statements are Needs review). The second run matched 21/21 (`experiments/output/readiness_cases.md`). The first run's output file was overwritten. |
| Clarification answers in-app | Not started | Questions are shown; for now the user edits the inputs and reruns. |
| Fast / Comprehensive modes | Not started | Shown as disabled ("not available yet"). |
| Reviewer pass | Not started | Planned as optional. It must not overwrite checker findings. No accuracy claim. |
| Demo video | Done | `experiments/output/Readiness_Demo.mp4` (live run; model waits sped up 4× and labeled). |
