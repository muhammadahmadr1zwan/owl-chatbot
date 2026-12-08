# readiness_app: synthetic cases through POST /api/check (live)

- SYNTHETIC demonstration fixtures for the readiness web app (readiness_app/). Quality labels describe how the drafts were written; they are not grades produced by the tool.
- Run at: 2026-12-08T13:01:51-05:00
- Code revision: 28a1366
- Expectations: `fixtures/readiness/expected_findings_web_app.json` (2026-10-27, before any live run of these drafts through readiness_app/)
- Matcher amendment: 2026-10-27 20:35, after the 20:32 run: added the keywords 'importance' and 'significance' to the implications matcher because the model named that requirement 'Findings importance' / 'Findings significance' and the original keywords reported it as 'not returned'. No expected status was changed. Saved responses were re-scored offline (run_web_app_cases.py --rescore).

## draft_1_complete.txt (Complete)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_2_okay.txt (Okay: missing an explicit limitation)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_3_failing.txt (Weak: missing several required elements)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_2_okay.txt + added limitation sentence (Okay draft after revision)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.
