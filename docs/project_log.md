# Project log

A running record of what was built, why, and what was tested. Newest first. Result labels used here:
**new live** (run against Purdue GenAI on that date), **new local** (run on that date without a model), **historical** (an earlier run, saved in the repository), **unverified** (claimed or planned, no evidence here).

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
