# Project log

A running record of what was built, why, and what was tested. Newest first. Result labels used here:
**new live** (run against Purdue GenAI on that date), **new local** (run on that date without a model), **historical** (an earlier run, saved in the repository), **unverified** (claimed or planned, no evidence here).

## 2026-12-08: Startup fixes, final evaluation runs, final report, handoff

**Why.** Final submission is due Sunday, December 13, 2026: source code on GitHub shared with Dr. Uslu, a 3–5 page report (Abstract; Introduction; Methodology; Results; Conclusions, limitations, and future work), and an optional ~30-second pitch video. A teammate hit a startup error at the November 18 meeting; the exact message was not captured (no recording or transcript found), so every reproducible startup failure was tested in a fresh clone instead.

**Starting point.** Branch `cursor/meeting-2026-11-18-handoff-04b0` at `c419c7b` (on GitHub) was the most complete version. The November 3 uncommitted conflict-check work in a separate local folder (`owl-chatbot`, on `main` at `b4672f8`) was superseded by the November 17 branch and left untouched. Work continues on the local branch `final-submission-2026-12`.

**What changed.**
- `readiness_app/server.py`: `.env` saved as UTF-16 (Notepad, `echo >` in PowerShell) crashed startup, and UTF-8 with BOM silently dropped the key; both are now read. A rejected key (HTTP 401/403), an unreachable service, a missing key, and no usable model each print a specific message, also shown on the page (`/api/health` field `ai_problem`). A busy port exits with a clear message instead of a `WinError 10013` traceback. The startup line uses `-` instead of `·`, which was garbled in some Windows consoles. In local-only mode, title and lead-in lines ("Assignment: …", "Your summary must:") are no longer listed as requirements.
- `readiness_app/OwlUI.js`: the status line says why the AI checker is not available.
- `experiments/`: runners take `--name` so new runs never overwrite saved ones, and record time zone and code revision. New `run_edge_cases.py` (9 input and failure cases over HTTP) and `run_browser_check.py` (9-step Playwright workflow, including a simulated model failure). The recorders detect a live model from `/api/health` instead of the status text.
- `README.md`: Windows PowerShell and macOS/Linux setup, startup-message table, test and evaluation commands. Recording guide and presenter script updated for the new startup line.
- `docs/report/`: final report (`Purdue_OWL_Academic_Assistant_Final_Report.docx` / `.pdf`, 4 pages) and `build_report.py`. `docs/final_handoff.md`: status, commands, owners.

**Tests and runs** (all saved in `experiments/output/`, code revision recorded in each file).
- New local: `py -m unittest discover -s tests` 52 of 52 OK (28 in `test_readiness_app`, including 7 new startup tests).
- New local: conflict cases 7/7 (`instruction_conflict_cases_2026-12-08_local.md`), edge cases 9/9 (`edge_cases_2026-12-08_local.md`), browser workflow 9/9 (`browser_check_2026-12-08_local.md`, screenshots in the folder of the same name). These show the code behaves as specified; they do not show the live AI connection works.
- New live, failed: about 12:50–13:08 ET, `/models` answered in 0.3 s but chat requests timed out after 180 s (`llama3.3:70b`, `llama3.1:latest`). All four drafts timed out: `web_app_cases_2026-12-08_live_timeout.md`.
- New live, partial (`llama3.3:70b`, revision `a89ac0f`): run 1 at 13:26, `web_app_cases_2026-12-08_live_partial.md`: complete and okay drafts timed out, weak 4/6, revision 6/6. Run 2 at 13:30, `web_app_cases_2026-12-08_live_run2.md`: complete 5/6, okay 6/6, weak 4/6, revision timed out. Every returned status equals the October 27 status. The new weak-draft miss is the scorer: the model called the requirement "Explain findings' relevance", which no matcher keyword covers; its status (Needs review) is acceptable. The matcher was not changed.
- New live, partial: conflict cases at 13:43, `instruction_conflict_cases_2026-12-08_live_partial.md`: 3 cases answered and matched, 4 timed out. A model timeout returns no results at all, including the word count.
- Fresh clone + clean venv + documented install + launch: see `docs/final_handoff.md` for the final-revision check.

**Corrections to earlier notes.**
- The conflicting-limits case is an intentional test. Showing both passages and "Ask your instructor" is the expected behavior, not a bug.
- Passing local tests does not prove the live Purdue GenAI connection works; live runs are reported separately.
- Access to Purdue GenAI after graduation is unresolved and is not a prerequisite for submission.

**Published and submitted.** The branch was pushed and GitHub `main` fast-forwarded to it on December 8. The 30-second pitch (`demos/pitch_2026-12-08.mp4`, outside git; recorder `experiments/record_pitch.py`) uses a live Purdue GenAI check for the ordinary case, with the model wait cut and labeled, and a Word Count only check (no model call) for the conflict case. Purdue GenAI was slow again after 14:00: a one-word test request took 166 s, longer than the app's 75 s limit, so the first recording attempts timed out. The team meeting was cancelled; Muhammad submits by email.

## 2026-11-17: Conflicting word limits; handoff for the November 18 meeting

**Why.** On November 3 Dr. Uslu asked for a revised demo that starts with an ordinary student task and then shows a tricky, useful case, and suggested flagging contradictory assignment requirements. He also asked for this running record.

**Starting point.** GitHub `main` at `b4672f8` (October 28, "Move the OWL chatbot into legacy and publish the readiness checker"). No other branches or newer commits on GitHub. The baseline had no conflict detection: given "Write 500–600 words" and "The same submission must be at least 800 words", it used the first limit, marked a 155-word draft Missing, and ignored the second limit.

**What changed.**
- `readiness_app/server.py`: the word-limit parser now reads every explicit limit with the exact clause that states it, instead of only the first match. When two mandatory limits for the whole submission cannot both be met, the response includes an `instruction_issues` entry with both passages, one explanation and "Ask your instructor which word limit applies". Word count stays computed and is marked Needs review. Content checks run unchanged. Passages are checked against the instructions with the existing `quote_exists`.
  - Not reported as conflicts: a separate minimum and maximum (combined into one range), limits naming a part (abstract, introduction, main text, each entry…), recommended or optional lengths, and an explicit replacement ("Correction: … instead"). A replacement uses the later limit and shows both passages.
  - Reported as "Word limit needs clarification" instead of a conflict: a replacement mentioned without saying which limit it is, or limits that may belong to different drafts ("revised draft").
- `readiness_app/OwlUI.js`, `style.css`: compact **Instruction issues** box above the status cards.
- Short length-only clauses ("Write 500–600 words.") are no longer repeated as content placeholders in local-only mode.
- Fixture `fixtures/readiness/instruction_conflicts/assignment_instructions_conflicting_limits.txt`: the original synthetic assignment plus one line, "Length note: the same summary must be at least 300 words." Six cases with expectations written before running: `fixtures/readiness/instruction_conflicts/cases.json`.
- `experiments/run_instruction_conflict_cases.py` (cases through `POST /api/check`), `experiments/record_conflict_demo.py` (records the revised demo).

**Tests and runs.**
- New local: `python -m unittest discover -s tests` passed 44 of 44 (35 existing + 9 new). The existing 35 also passed before any change, once `openai` from the legacy requirements was installed.
- New local: all 7 cases (ordinary + 6 conflict cases) matched their expectations through the running app: `experiments/output/instruction_conflict_cases.md`. No model was configured, so content items in that file are placeholders.
- New local: `readiness_app/Muhammad_Evidence_Guard.py` still prints "10 assertions passed; no API calls". It is a standalone check. The server imports its `quote_exists`; `reviewer_gate` is not used by the app.
- Not run: no new live Purdue GenAI request. The machine used for this pass had no Purdue key; `https://genai.rcac.purdue.edu/api/models` answered HTTP 401 without one. The ordinary-flow model results below are therefore historical.
- New local recording: `demos/assignment_readiness_instruction_conflicts_LOCAL_ONLY.mp4` (1:48, not in git, labeled local-only in every caption). The live revised video is **not recorded**.

**Historical results kept as the evidence baseline** (October 27, 20:32 run, `llama3.3:70b`, `experiments/output/web_app_cases.md`; three synthetic drafts, expectations written beforehand):

| Case | Matches | Model time | Note |
|---|---|---|---|
| Complete draft | 5/6 | 35.7 s | Asked for clearer implications although the draft says why the findings matter (its reference list follows that sentence). |
| Okay draft | 6/6 | 19.3 s | Limitation correctly Missing: the draft implies but never states one. |
| Weak draft | 5/6 | 12.9 s | Accepted "The study found that feedback helps students." as Present for findings; expected Missing or Needs review. The quote is real; the judgment is too generous. |
| Okay draft + limitation sentence | 6/6 | 15.1 s | Limitation changed Missing → Present. |

The implications keyword matcher was amended after that run (added "importance", "significance"); saved outputs were re-scored without changing any expected status. This is a small synthetic evaluation, not evidence of general accuracy or of beating a general-purpose LLM.

Earlier, separate two-model experiment (historical): the `llama3.3:70b` checker judged the same 83-word synthetic case correctly twice; a `mistral:latest` reviewer changed a correct Missing limitation to Needs review, and in its second run quoted a sentence absent from the draft. The second reviewer stays out of the app (Detailed mode disabled).

**Remaining limits.**
- Only word limits are checked for contradictions. No section-level counting, so two limits for the same section are not compared.
- The web app has no rubric field; a rubric must be pasted into the instructions text.
- The conflict check runs only when Word Count is selected.
- Wording outside the supported patterns (for example "around 500 words" or a bare "800 words") is not read as a limit.
- Model judgments can be wrong with a real quote (weak-draft findings above).

**Next decision (for Dr. Uslu, November 18).** Improve how the checker judges evidence (for example, a vague sentence like "feedback helps students" must not be Present for findings), or extend the conflict check to another requirement type. Proposed acceptance check for the evidence option: on the weak draft, findings is Missing or Needs review in 3 of 3 live runs, with no regression on the complete and okay drafts.

## 2026-11-03: Advisor meeting (from team notes; not recorded in the repository before today)

Dr. Uslu watched the October 27 video, called it a good starting point, asked for a revised demo (ordinary task, then a tricky case), suggested flagging contradictory requirements, and asked for a running GitHub record, to be polished into an academic final report in the last two weeks. Organization, citations and tone remain disabled. Post-graduation Purdue resource access and mentorship: he still needed to email Ashley and check his teaching schedule; nothing confirmed.

## 2026-10-27 / 10-28: Live web app run and published checker

Historical. See `demos/README.md` (live-run log, including the 19:47–20:18 service timeouts) and `experiments/output/web_app_cases.md`. Published to GitHub as `b4672f8` on October 28.

## Report notes (to expand in the final two weeks)

- Problem framing: students check drafts against explicit requirements before submission; no grade prediction.
- Design choices to justify: Python for exact checks (word count, limit conflicts) versus the model for content; quote validation as a necessary but insufficient check; descriptive uncertainty instead of confidence percentages; disabling untested controls.
- Evaluation so far: three synthetic drafts plus a revision (historical, above); six deterministic conflict cases (new local). Needed: real course assignments, repeated live runs, and an error analysis of over-generous Present judgments.
