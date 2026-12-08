# readiness_app: synthetic cases through POST /api/check (live)

- SYNTHETIC demonstration fixtures for the readiness web app (readiness_app/). Quality labels describe how the drafts were written; they are not grades produced by the tool.
- Run at: 2026-12-08T13:26:12-05:00
- Code revision: a89ac0f
- Expectations: `fixtures/readiness/expected_findings_web_app.json` (2026-10-27, before any live run of these drafts through readiness_app/)
- Matcher amendment: 2026-10-27 20:35, after the 20:32 run: added the keywords 'importance' and 'significance' to the implications matcher because the model named that requirement 'Findings importance' / 'Findings significance' and the original keywords reported it as 'not returned'. No expected status was changed. Saved responses were re-scored offline (run_web_app_cases.py --rescore).

## draft_1_complete.txt (Complete)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_2_okay.txt (Okay: missing an explicit limitation)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_3_failing.txt (Weak: missing several required elements)

Model `llama3.3:70b`, 118.4 s model time, 118.5 s total. Matches: 4/6.

Summary: The draft lacks key elements, most importantly identifying the authors and publication year, and stating a limitation of the study. It needs significant revision to meet the assignment requirements.

| Requirement | Status | Evidence / explanation | Next action | Source |
|---|---|---|---|---|
| Meet the word limit | Missing | Draft: 58 words. Required: 150–250 words. | Adjust draft length to meet the stated limit. | Python word count |
| Identify authors | Missing | Authors are not mentioned. | Add the authors' names and publication year to the first sentence. | Purdue GenAI (quotes verified) |
| Describe study method | Needs review | “Some students got comments and some got a checklist.” | Provide more details about the study's participants and comparisons. | Purdue GenAI (quotes verified) |
| Report main findings | Present | “The study found that feedback helps students.” | — | Purdue GenAI (quotes verified) |
| State a limitation | Missing | No limitation is mentioned. | Add a sentence discussing a limitation of the study. | Purdue GenAI (quotes verified) |
| Explain findings' relevance | Needs review | “I think teachers should give more feedback because students like it and it makes them feel supported in their work.” | Rewrite the final sentence to clearly explain why the findings matter for writing courses. | Purdue GenAI (quotes verified) |

| Expected key | Acceptable | Actual | Match |
|---|---|---|---|
| authors_year | Missing | Missing | yes |
| method | Missing, Needs review | Needs review | yes |
| findings | Missing, Needs review | Present | NO |
| limitation | Missing | Missing | yes |
| implications | Missing, Needs review | not returned | NO |
| word_count | Missing | Missing | yes |

## draft_2_okay.txt + added limitation sentence (Okay draft after revision)

Model `llama3.3:70b`, 23.5 s model time, 23.5 s total. Matches: 6/6.

Summary: The draft meets most requirements but needs improvement in stating why the findings matter for writing courses. The student should add a sentence explaining the significance of the study's results for writing courses.

| Requirement | Status | Evidence / explanation | Next action | Source |
|---|---|---|---|---|
| Meet the word limit | Present | Draft: 174 words. Required: 150–250 words. | — | Python word count |
| Authors and year | Present | “Lee and Ortiz (2023)” | — | Purdue GenAI (quotes verified) |
| Study method | Present | “Eighty first-year undergraduates were split into two groups for six weeks.” | — | Purdue GenAI (quotes verified) |
| Main findings | Present | “The instructor-comment group had higher final scores and made more substantive revisions than the checklist group.” | — | Purdue GenAI (quotes verified) |
| Limitation | Present | “One limitation is that the study included only one course at one university, so the results may not generalize.” | — | Purdue GenAI (quotes verified) |
| Findings significance | Missing | The draft does not explain why the findings are important for writing courses. | Add a sentence explaining the significance of the study's results for writing courses. | Purdue GenAI (quotes verified) |

| Expected key | Acceptable | Actual | Match |
|---|---|---|---|
| authors_year | Present | Present | yes |
| method | Present, Needs review | Present | yes |
| findings | Present | Present | yes |
| limitation | Present | Present | yes |
| implications | Missing, Needs review | Missing | yes |
| word_count | Present | Present | yes |
