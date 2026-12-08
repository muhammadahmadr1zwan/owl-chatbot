# readiness_app: browser workflow check

- Run at: 2026-12-08T13:13:18-05:00
- Code revision: 28a1366
- Content checker: local only (no AI model configured)
- Browser: headless Chromium (Playwright). Screenshots: `experiments/output/browser_check_2026-12-08_local/`
- Passed 9 of 9 steps.

| Step | Expected | Actual | Pass |
|---|---|---|---|
| Page, CSS, script and backend load | all 200, styled page, checker line filled from /api/health | {'/': 200, 'style.css': 200, 'OwlUI.js': 200, 'health': 200}; checker line: AI checker not available: No GENAI_API_KEY found in the .env file in the repository root. Only word count gives real results; content items will be Needs review. | yes |
| Upload TXT instructions and DOCX draft | both extracted into editable boxes | instructions 92 words, draft 155 words | yes |
| Check: word count and content | word count Present (155 of 150-250); content from the model, or Needs review without one | word count Present; content: Read the assigned article (Lee & Ortiz, 2023) and write a summary for a classmate who has not read it. Your summary must be between 150 and  = Needs review, Identify the article's authors and publication year in the first sentence. = Needs review, Describe the study's method, including who participated and what the researchers compared. = Needs review, Report the study's main findings. = Needs review, State at least one limitation of the study. = Needs review, End with one sentence explaining why the findings matter for writing courses. = Needs review | yes |
| Editing the draft marks results outdated | 'Outdated results' notice appears | Outdated results: inputs or settings changed. Run Check Assignment to refresh. | yes |
| Recheck after revision | notice cleared; with a model the limitation should become Present | limitation: Needs review ; notice visible: False | yes |
| Pasted conflicting instructions (word count only) | Instruction issues box with both passages and 'ask your instructor'; word count Needs review | Instruction issues (1) / Conflicting word limits / From the instructions: “Your summary must be between 150 and 250 words.” / From the instructions: “Length note: the same summary must be at least 300 words.” / These limits apply to the same submission but cannot both be met: 150–250 words versus at least 300 words. / Next: Ask your instructor which word limit applies before revising for length.; word count Needs review | yes |
| Unfinished checks stay disabled | organization, citations, tone disabled | [True, True, True] | yes |
| No browser console errors or failed requests (before the simulated failure) | none | console errors: []; failed requests: [] | yes |
| SIMULATED model failure | red Processing error; no Missing results shown | Processing error: Model request failed after 2 attempts (TimeoutError). No content results were generated; try again.; results panel visible: False | yes |
