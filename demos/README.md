# Revised demo: ordinary case, then conflicting instructions (November 17, 2026)

No revised video recorded after the November 3 meeting was found in this repository or on its GitHub branches. Whether one was recorded or sent elsewhere is unverified.

- `assignment_readiness_instruction_conflicts_LOCAL_ONLY.mp4` (1:48, 1920×1080, not in git): recorded November 17 with
  `python experiments/record_conflict_demo.py --local-only` on a machine **without** a Purdue GenAI key. Every caption is
  prefixed "LOCAL-ONLY RUN, NO AI MODEL CALLED". Word count and the Instruction issues box are real Python results; the content
  items are placeholders marked Needs review, and the limitation revise-and-recheck step is skipped. It is not the live revised demo.
  Wait log: `assignment_readiness_instruction_conflicts_LOCAL_ONLY_timeline.json` (no model waits).
- The live version, `assignment_readiness_instruction_conflicts.mp4`, has **not** been recorded yet. Steps: `RECORDING_GUIDE.md`, section "Revised demo".

# Assignment readiness demo (October 27, 2026)

Video (OneDrive): https://purdue0-my.sharepoint.com/:v:/g/personal/rizwan0_purdue_edu/IQDtKE2grRWhRLjg1TTr9-hsAYPda7GJBOJk1ygxBh5ts7E?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=4IQ7xb

The mp4 and webm are not in git (they are large). They stay in this folder locally and in Downloads.

- `assignment_readiness_demo.mp4`: 2:34, 1920×1080. Live run of `readiness_app/` against Purdue GenAI
  (`llama3.3:70b`), recorded from the browser page only. Synthetic assignment and the "okay" draft
  (`fixtures/readiness/draft_2_okay.txt`), then a revision that adds a limitation sentence and a recheck.
  The two model waits (113 s, which included one timeout and automatic retry, and 16 s) are sped up 6× and labeled
  "Processing wait shortened". Captions are a recording overlay; result captions are read from the page.
- `assignment_readiness_raw.webm`: unedited recording. `assignment_readiness_timeline.json`: wait timestamps.
- Supporting results for all three drafts: `experiments/output/web_app_cases.md` (20:32 run).
  Expected findings were written beforehand in `fixtures/readiness/expected_findings_web_app.json`.

## Live-run log (honest record)

| Time | What happened |
|---|---|
| 19:47–19:58 | All four case requests timed out (2 × 75 s each). Probes showed every chat model timing out while `/api/models` answered in 0.3 s: a service-side stall. Saved as `experiments/output/web_app_cases_timeout_run_1947.*`. |
| 20:09 | Service answered again. |
| 20:18 | Case 1 succeeded (92.8 s incl. a retry); cases 2, 3 and the revision timed out. Saved as `web_app_cases_run_2018.*`. |
| 20:24 / 20:29 (finished) | Two complete video takes; the second (after a caption wording fix) is the MP4. Both returned the same statuses. |
| 20:32 | All four cases succeeded (13–36 s each). |

Matching against the pre-written expectations (after a keyword-matcher fix, documented in the expectations file): **22 of 24**.
The two mismatches are the model's own results and were not edited:

- Complete draft: "End with why the findings matter" came back **Needs review** (expected Present). The draft's reference list follows that sentence, so it is not literally the last sentence.
- Weak draft: "The study found that feedback helps students." was marked **Present** for main findings (expected Missing or Needs review). The quote exists in the draft, but the judgment is too generous: quote verification does not prove interpretation.

Key test passed in every run: the okay draft's implied limitation (one course, one university) was **Missing**, and became **Present** only after an explicit limitation sentence was added.
