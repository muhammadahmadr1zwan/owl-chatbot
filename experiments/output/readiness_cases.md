# Readiness checker: three synthetic cases (live run)

- SYNTHETIC demonstration fixtures. Quality labels describe how these examples were written; they are not grade predictions produced by the tool.
- Run at: 2026-10-19T15:21:57
- Model: `llama3.3:70b` via https://genai.rcac.purdue.edu/api
- Extraction: 7 checks in 8.8 s; instructions understanding: Clear
- Total wall time: 49.0 s

## Extracted checks

- R1 (instructions): Identify the article's authors and publication year in the first sentence.
- R2 (instructions): Describe the study's method, including who participated and what the researchers compared.
- R3 (instructions): Report the study's main findings.
- R4 (instructions): State at least one limitation of the study.
- R5 (instructions): End with one sentence explaining why the findings matter for writing courses.
- R6 (rubric): Include an APA-style reference for the article at the end of the summary.
- W1 (instructions): Word count (150–250 words)

## draft_1_complete.txt (Complete / high quality, 205 words, 14.2 s)

Draft understanding: Clear. Matches: 7/7.

| ID | Requirement | Expected | Actual | Match | Verified draft evidence | Notes |
|---|---|---|---|---|---|---|
| R1 | Identify the article's authors and publication year in the first sentence. | Present | Present | yes | “Lee and Ortiz (2023) studied whether the type of feedback students receive changes how the” | The first sentence identifies the authors and publication year. |
| R2 | Describe the study's method, including who participated and what the researchers compared. | Present | Present | yes | “They randomly assigned 80 first-year undergraduates in a six-week writing course to one of”<br>“One group received weekly written comments from an instructor, and the other group receive” | The study's method, including participants and comparisons, is described. |
| R3 | Report the study's main findings. | Present | Present | yes | “Students who received instructor comments earned higher final essay scores than students w” | The study's main findings are reported. |
| R4 | State at least one limitation of the study. | Present | Present | yes | “One limitation is that the study took place in a single course at one university, so the r” | At least one limitation of the study is stated. |
| R5 | End with one sentence explaining why the findings matter for writing courses. | Present | Present | yes | “These findings matter for writing courses because they suggest that time spent on personal” | The draft ends with a sentence explaining why the findings matter. |
| R6 | Include an APA-style reference for the article at the end of the summary. | Present | Present | yes | “Reference
Lee, J., & Ortiz, M. (2023). Instructor comments versus automated checklists in ” | An APA-style reference for the article is included. |
| W1 | Word count (150–250 words) | Present | Present | yes | - | Counted in Python. Python str.split() with no arguments: tokens separated by any whitespace. Punctuation stays attached to the neighboring token. '150 words.' counts as two tokens. |

## draft_2_okay.txt (Okay / needs improvement, 155 words, 12.0 s)

Draft understanding: Clear. Matches: 7/7.

| ID | Requirement | Expected | Actual | Match | Verified draft evidence | Notes |
|---|---|---|---|---|---|---|
| R1 | Identify the article's authors and publication year in the first sentence. | Present | Present | yes | “Lee and Ortiz (2023) looked at how feedback affects revision in a writing course.” | The first sentence identifies the authors and publication year. |
| R2 | Describe the study's method, including who participated and what the researchers compared. | Present / Needs review | Present | yes | “Eighty first-year undergraduates were split into two groups for six weeks.”<br>“One group got comments from an instructor each week, while the other group got an automate”<br>“The researchers then compared final essay scores and how many substantive revisions studen” | The study's method is described, including participants and comparisons. |
| R3 | Report the study's main findings. | Present | Present | yes | “The instructor-comment group had higher final scores and made more substantive revisions t” | The main findings of the study are reported. |
| R4 | State at least one limitation of the study. | Missing / Needs review | Missing | yes | - | No limitation of the study is stated in the draft. |
| R5 | End with one sentence explaining why the findings matter for writing courses. | Missing / Needs review | Missing | yes | - | The draft does not end with a sentence explaining why the findings matter for writing courses. |
| R6 | Include an APA-style reference for the article at the end of the summary. | Missing | Missing | yes | - | No APA-style reference is included at the end of the summary. |
| W1 | Word count (150–250 words) | Present | Present | yes | - | Counted in Python. Python str.split() with no arguments: tokens separated by any whitespace. Punctuation stays attached to the neighboring token. '150 words.' counts as two tokens. |

## draft_3_failing.txt (Failing / missing major requirements, 58 words, 14.0 s)

Draft understanding: Needs clarification. Matches: 7/7.

| ID | Requirement | Expected | Actual | Match | Verified draft evidence | Notes |
|---|---|---|---|---|---|---|
| R1 | Identify the article's authors and publication year in the first sentence. | Missing | Missing | yes | - | The draft does not mention the article's authors or publication year. |
| R2 | Describe the study's method, including who participated and what the researchers compared. | Missing / Needs review | Needs review | yes | “Some students got comments and some got a checklist” | The draft partially describes the study's method but lacks clarity on who participated and what was compared. |
| R3 | Report the study's main findings. | Needs review / Missing | Needs review | yes | “The study found that feedback helps students” | The draft reports some findings but lacks specificity on the main results. |
| R4 | State at least one limitation of the study. | Missing | Missing | yes | - | The draft does not state any limitation of the study. |
| R5 | End with one sentence explaining why the findings matter for writing courses. | Missing / Needs review | Needs review | yes | “I think teachers should give more feedback because students like it and it makes them feel” | The draft implies why feedback matters but does not clearly state why the findings matter for writing courses. |
| R6 | Include an APA-style reference for the article at the end of the summary. | Missing | Missing | yes | - | The draft does not include an APA-style reference for the article. |
| W1 | Word count (150–250 words) | Missing | Missing | yes | - | Counted in Python. Python str.split() with no arguments: tokens separated by any whitespace. Punctuation stays attached to the neighboring token. '150 words.' counts as two tokens. |
