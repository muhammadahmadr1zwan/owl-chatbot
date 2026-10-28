# readiness_app: synthetic cases through POST /api/check (live)

- SYNTHETIC demonstration fixtures for the readiness web app (readiness_app/). Quality labels describe how the drafts were written; they are not grades produced by the tool.
- Run at: 2026-10-27T19:57:48
- Expectations: `fixtures/readiness/expected_findings_web_app.json` (2026-10-27, before any live run of these drafts through readiness_app/)

## draft_1_complete.txt (Complete)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_2_okay.txt (Okay: missing an explicit limitation)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_3_failing.txt (Weak: missing several required elements)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_2_okay.txt + added limitation sentence (Okay draft after revision)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.
