# readiness_app: synthetic cases through POST /api/check (live)

- SYNTHETIC demonstration fixtures for the readiness web app (readiness_app/). Quality labels describe how the drafts were written; they are not grades produced by the tool.
- Run at: 2026-10-27T20:32:38
- Expectations: `fixtures/readiness/expected_findings_web_app.json` (2026-10-27, before any live run of these drafts through readiness_app/)
- Matcher amendment: 2026-10-27 20:35, after the 20:32 run: added the keywords 'importance' and 'significance' to the implications matcher because the model named that requirement 'Findings importance' / 'Findings significance' and the original keywords reported it as 'not returned'. No expected status was changed. Saved responses were re-scored offline (run_web_app_cases.py --rescore).

## draft_1_complete.txt (Complete)

Model `llama3.3:70b`, 35.7 s model time, 35.7 s total. Matches: 5/6.

Summary: The draft is mostly ready but needs a clearer explanation of why the findings matter for writing courses. The student should revise the final sentence to explicitly state the implications for writing courses.

| Requirement | Status | Evidence / explanation | Next action | Source |
|---|---|---|---|---|
| Meet the word limit | Present | Draft: 205 words. Required: 150–250 words. | — | Python word count |
| Identify authors | Present | “Lee and Ortiz (2023)” | — | Purdue GenAI (quotes verified) |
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

Model `llama3.3:70b`, 19.3 s model time, 19.3 s total. Matches: 6/6.

Summary: The draft is mostly ready but lacks a clear statement of the study's limitation and an explanation of why the findings matter for writing courses. The student should add these elements to complete the summary.

| Requirement | Status | Evidence / explanation | Next action | Source |
|---|---|---|---|---|
| Meet the word limit | Present | Draft: 155 words. Required: 150–250 words. | — | Python word count |
| Authors and year | Present | “Lee and Ortiz (2023)” | — | Purdue GenAI (quotes verified) |
| Study method | Present | “Eighty first-year undergraduates were split into two groups for six weeks.” | — | Purdue GenAI (quotes verified) |
| Main findings | Present | “The instructor-comment group had higher final scores and made more substantive revisions than the checklist group.” | — | Purdue GenAI (quotes verified) |
| Limitation statement | Missing | The draft does not explicitly state a limitation of the study. | Add a sentence stating a limitation, such as the sample size or population. | Purdue GenAI (quotes verified) |
| Findings importance | Missing | The draft does not explain why the findings matter for writing courses. | Add a sentence explaining the significance of the findings for writing courses. | Purdue GenAI (quotes verified) |

| Expected key | Acceptable | Actual | Match |
|---|---|---|---|
| authors_year | Present | Present | yes |
| method | Present, Needs review | Present | yes |
| findings | Present | Present | yes |
| limitation | Missing, Needs review | Missing | yes |
| implications | Missing, Needs review | Missing | yes |
| word_count | Present | Present | yes |

## draft_3_failing.txt (Weak: missing several required elements)

Model `llama3.3:70b`, 12.9 s model time, 12.9 s total. Matches: 5/6.

Summary: The draft lacks key elements, most importantly identifying the authors and publication year, and stating a limitation of the study. It needs significant revision to meet the assignment requirements.

| Requirement | Status | Evidence / explanation | Next action | Source |
|---|---|---|---|---|
| Meet the word limit | Missing | Draft: 58 words. Required: 150–250 words. | Adjust draft length to meet the stated limit. | Python word count |
| Authors and year | Missing | The draft does not mention the authors or publication year. | Add the authors' names and publication year to the first sentence. | Purdue GenAI (quotes verified) |
| Study method | Needs review | “Some students got comments and some got a checklist.” | Provide more details about the study's participants and comparisons. | Purdue GenAI (quotes verified) |
| Main findings | Present | “The study found that feedback helps students.” | — | Purdue GenAI (quotes verified) |
| Limitation of study | Missing | The draft does not mention any limitations of the study. | Add a sentence discussing a limitation of the study. | Purdue GenAI (quotes verified) |
| Findings importance | Needs review | “I think teachers should give more feedback because students like it and it makes them feel supported in their work.” | Revise the final sentence to explicitly state the significance of the findings for writing courses. | Purdue GenAI (quotes verified) |

| Expected key | Acceptable | Actual | Match |
|---|---|---|---|
| authors_year | Missing | Missing | yes |
| method | Missing, Needs review | Needs review | yes |
| findings | Missing, Needs review | Present | NO |
| limitation | Missing | Missing | yes |
| implications | Missing, Needs review | Needs review | yes |
| word_count | Missing | Missing | yes |

## draft_2_okay.txt + added limitation sentence (Okay draft after revision)

Model `llama3.3:70b`, 15.1 s model time, 15.1 s total. Matches: 6/6.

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
