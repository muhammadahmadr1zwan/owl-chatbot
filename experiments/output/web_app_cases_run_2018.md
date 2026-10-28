# readiness_app: synthetic cases through POST /api/check (live)

- SYNTHETIC demonstration fixtures for the readiness web app (readiness_app/). Quality labels describe how the drafts were written; they are not grades produced by the tool.
- Run at: 2026-10-27T20:18:41
- Expectations: `fixtures/readiness/expected_findings_web_app.json` (2026-10-27, before any live run of these drafts through readiness_app/)

## draft_1_complete.txt (Complete)

Model `llama3.3:70b`, 92.8 s model time, 92.9 s total. Matches: 5/6.

Summary: The draft is mostly ready but needs a clearer explanation of why the findings matter for writing courses. The student should revise the final sentence to explicitly state the implications for writing courses.

| Requirement | Status | Evidence / explanation | Next action | Source |
|---|---|---|---|---|
| Meet the word limit | Present | Draft: 205 words. Required: 150–250 words. | — | Python word count |
| Identify authors and year | Present | “Lee and Ortiz (2023) studied whether the type of feedback students receive changes how they revise their essays.” | — | Purdue GenAI (quotes verified) |
| Describe study method | Present | “They randomly assigned 80 first-year undergraduates in a six-week writing course to one of two conditions.” | — | Purdue GenAI (quotes verified) |
| Report main findings | Present | “Students who received instructor comments earned higher final essay scores than students who received only the checklist, and they also made more substantive revisions.” | — | Purdue GenAI (quotes verified) |
| State limitation | Present | “One limitation is that the study took place in a single course at one university, so the results may not apply to other schools or to longer courses.” | — | Purdue GenAI (quotes verified) |
| Explain why findings matter | Needs review | “These findings matter for writing courses because they suggest that time spent on personal comments may lead students to revise more deeply than automated checklists do.” | Revise the final sentence to explicitly state the implications for writing courses. | Purdue GenAI (quotes verified) |

| Expected key | Acceptable | Actual | Match |
|---|---|---|---|
| authors_year | Present | Present | yes |
| method | Present | Present | yes |
| findings | Present | Present | yes |
| limitation | Present | Present | yes |
| implications | Present | Needs review | NO |
| word_count | Present | Present | yes |

## draft_2_okay.txt (Okay: missing an explicit limitation)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_3_failing.txt (Weak: missing several required elements)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.

## draft_2_okay.txt + added limitation sentence (Okay draft after revision)

**Processing error:** Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.
