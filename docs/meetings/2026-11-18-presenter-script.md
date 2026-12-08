# November 18, 2026 meeting with Dr. Suleyman Uslu: presenter script

Presenters: **Yassir Khalaf** (opening, both demos) and **Taemoor Hasan** (evidence, close). Muhammad Ahmad Rizwan will not attend.
Length: about 15 minutes plus questions. Read the quoted lines as written. When the screen shows something different from this script, say what the screen shows.

**Code tested for this script:** branch `cursor/meeting-2026-11-18-handoff-04b0`, built on GitHub `main` at `b4672f8`. Use the commit Muhammad names when he shares the branch.
**Repository:** https://github.com/muhammadahmadr1zwan/owl-chatbot

Result labels used below:
- **Historical**: the saved October 27 live run on Purdue GenAI. It is on GitHub `main`.
- **New local**: run on November 17 without the AI model. Covers word count and the conflict check, which run in Python.
- **Not yet run live**: the conflict example has never been sent to Purdue GenAI. Tomorrow's run will be the first.

---

## Before the meeting: five-minute rehearsal checklist (each presenter, on your own laptop)

Use **only your own** Purdue GenAI key. Never ask for, paste, or screen-share Muhammad's key. Never show `.env` or the server terminal on screen.

1. Get the code (PowerShell). Run the first command only if you don't already have a clone:
   ```powershell
   git clone https://github.com/muhammadahmadr1zwan/owl-chatbot.git
   cd owl-chatbot
   git fetch origin
   git checkout cursor/meeting-2026-11-18-handoff-04b0
   git log -1 --oneline
   ```
   If `checkout` says the branch doesn't exist, it hasn't been pushed yet. Message Muhammad. If it still isn't there at meeting time, use `main` and follow the "if the branch is missing" backup in Segment 3.
2. Install and add your key:
   ```powershell
   py -m pip install -r readiness_app\requirements.txt
   notepad .env
   ```
   In Notepad, type one line, `GENAI_API_KEY=` followed by your own key. Save and close. `.env` is gitignored.
3. Start the app:
   ```powershell
   cd readiness_app
   py server.py
   ```
   The terminal should print `Assignment Readiness: http://127.0.0.1:8000` and `AI checker: https://genai.rcac.purdue.edu/api - model llama3.3:70b` (before December 8 it printed `·` instead of `-`). If it says `AI checker: not available`, the line above it gives the reason (no key found, key rejected, service unreachable); see "Startup messages" in the repository README. Keep this window open, and minimize it before sharing your screen.
4. Open http://127.0.0.1:8000/ in Chrome or Edge. Just above the gold **Check Assignment** button, the line should read `AI checker: Purdue GenAI · model llama3.3:70b`. Zoom to 125% (Ctrl and +).
5. Do one full practice run of Segments 2 and 3. Note how long the model took. The page shows it in the grey line under the summary ("Live result from Purdue GenAI · model … · N s").
6. Open the backup tabs and leave them open:
   - README with the October 27 screenshots: https://github.com/muhammadahmadr1zwan/owl-chatbot#screenshots
   - Saved October 27 results: https://github.com/muhammadahmadr1zwan/owl-chatbot/blob/main/experiments/output/web_app_cases.md
   - Saved results screenshot: https://github.com/muhammadahmadr1zwan/owl-chatbot/blob/main/docs/images/03-results.png
   - Recheck screenshot: https://github.com/muhammadahmadr1zwan/owl-chatbot/blob/main/docs/images/04-recheck.png
   - Live-run log for October 27: https://github.com/muhammadahmadr1zwan/owl-chatbot/blob/main/demos/README.md
   - From your local checkout (these are on the branch, not on `main`), open each file in VS Code or a browser:
     - `docs/project_log.md`
     - `experiments/output/instruction_conflict_cases.md`
     - `docs/images/05-instruction-issues-local.png`
     - this script
7. Quick offline check (no API calls), from the repository root: `py -m unittest tests.test_readiness_app`. Expected result: `Ran 20 tests` … `OK` (as of November 18; 28 tests and `OK` from December 8 on).

Fixture files used below, all under `fixtures\readiness\` in your checkout:
- `assignment_instructions.txt`: the ordinary synthetic assignment
- `draft_2_okay.txt`: the "okay" draft, 155 words
- `instruction_conflicts\assignment_instructions_conflicting_limits.txt`: the tricky case

---

## Segment 1 (0:00–2:00): Yassir opens

**Screen:** share the browser tab with the GitHub README, https://github.com/muhammadahmadr1zwan/owl-chatbot.

**Yassir says:**
> "Muhammad couldn't join today. We'll show the normal assignment-readiness workflow, then a tricky case from your feedback, and Taemoor will explain what the results tell us."
>
> "Quick reminder of what it does. A student gives it the assignment instructions and their draft. For each explicit requirement it says Present, Missing, or Needs review, quotes the draft as evidence, and gives one next step. It doesn't grade."

**Action:** scroll the README to **Screenshots**. Point at the four October 27 images, then at the **Run it** section.

> "These screenshots and the results file are from the October 27 live run you saw. The app I'm about to run is the same Python web app, on our branch for today."
>
> "One thing upfront. The tricky case, conflicting word limits, is new since last week. We tested it offline, and today is its first run with the live model."

**Backup:** if GitHub won't load, open the local `README.md` in your checkout and say: "This is the same README from my local copy."

---

## Segment 2 (2:00–7:00): Yassir runs the ordinary case

**Screen:** switch to the app tab, http://127.0.0.1:8000/.

**Action:** point at the line above **Check Assignment**: `AI checker: Purdue GenAI · model llama3.3:70b`.

> "This line shows the app is connected to Purdue GenAI, and which model. The model is a setting, OWL_AI_MODEL, so we can change it without touching code."

**Action:** under **1. Assignment Instructions**, keep **Upload file** selected. Click **Choose File** and pick `fixtures\readiness\assignment_instructions.txt`. The status should read `assignment_instructions.txt · extracted 573 characters. Review or correct below.`

> "This is a synthetic assignment: summarize an article in 150 to 250 words, with five required elements. Number four says to state at least one limitation. You can upload a file or paste text, and you can correct the extracted text before checking."

**Action:** under **2. Student Draft**, click **Choose File** and pick `fixtures\readiness\draft_2_okay.txt`. Under the draft box it shows `Word count (estimated): 155`.

> "This is our 'okay' draft. It says all participants were in one course at one university, but it never calls that a limitation. That's the trap."

**Action:** scroll to **4. Select What to Check**. Point at the two ticked boxes, **Word Count** and **Required Content**, then at the three greyed-out ones: **Organization · Not available yet**, **Citations · Not available yet**, **Academic Tone · Not available yet**. Point at **6. Review Mode**, where **Detailed** reads `Not available yet (second reviewer)`.

> "Word count is calculated in Python, not by the model. Required content goes to the model. We disabled organization, citations, and tone because their prompts weren't reliable, and the second reviewer is off. We'll explain that if you'd like."

**Action:** click **Check Assignment**. The progress box reads `Sending the instructions and draft to Purdue GenAI… this usually takes 10–30 seconds.`

> "It's sending the instructions and the draft to Purdue GenAI now."

**Action, when results appear:** read the bold counts line aloud, then the summary sentence under it.
On October 27 (historical), the counts line read `4 Present · 2 Missing · 0 Needs review · 0 Not evaluated`.

**Action:** point at **Meet the word limit**: `Draft: 155 words. Required: 150–250 words.`

> "The word count comes from Python: 155 words, inside 150 to 250."

**Action:** point at the limitation item. On October 27 it was under **Missing (2)** as **Limitation statement**: `The draft does not explicitly state a limitation of the study.`, followed by a Next step.

> "This is the key test. The draft only hints at a limitation, so the checker doesn't count it. If an item is marked Present, its quote has been checked against the draft word for word."
>
> If the limitation shows something other than Missing, say: "This time the model marked it [read the status]. That differs from October 27, so we'll note it."

**Action, revise and recheck:** click inside the draft's **Extracted text (review and edit)** box. Press Ctrl+End, then Enter twice, and paste this sentence exactly:

`One limitation is that the study included only one course at one university, so the results may not generalize.`

Point at the yellow notice `Outdated results: inputs or settings changed. Run Check Assignment to refresh.` Click **Check Assignment** again.

> "I've added one explicit limitation sentence. The old results are marked outdated, and I'm checking again."

When results appear, point at the limitation item and its line `Changed: Missing → Present`. On October 27 (historical) it was **Limitation**, under **Present (5)**, word count 174, counts `5 Present · 1 Missing · 0 Needs review · 0 Not evaluated`. If the change line differs, read what's on screen.

> "Now that it's stated explicitly, it's Present, and the quote is the sentence I just added."

**Backup if the model stalls or fails.** The page shows a red `Processing error: …`, or the wait goes past about 90 seconds (each attempt times out at 75 seconds and is retried once). Switch to the README Screenshots tab, or open `docs/images/03-results.png` and then `04-recheck.png`, and say:

> "This is the saved October 27 run. The live connection did not finish successfully on this attempt."

Then walk through the same points on the screenshots: 155 words Present; Limitation statement Missing; after the added sentence, `Changed: Missing → Present`. Don't call the screenshots today's run.

---

## Segment 3 (7:00–10:00): Yassir shows the tricky case

> "You suggested flagging assignment instructions that contradict themselves. We added one narrow version: word limits that can't both apply to the same submission."

**Action:** click **Start Over** (top right of Results). Under **1. Assignment Instructions**, click **Choose File** and pick `fixtures\readiness\instruction_conflicts\assignment_instructions_conflicting_limits.txt`. The status should read `… extracted 632 characters`. Under **2. Student Draft**, pick `fixtures\readiness\draft_2_okay.txt` again. Scroll the instructions' **Extracted text** box to the bottom so both lines are visible:
- `Read the assigned article … Your summary must be between 150 and 250 words.`
- `Length note: the same summary must be at least 300 words.`

> "It's the same assignment with one added line: the same summary must be at least 300 words. That can't be true at the same time as 150 to 250 words. In a real course, that happens when instructions get edited in two places."

**Action:** leave both checks ticked. Click **Check Assignment**.

**Action, when results appear:** point at the blue box **Instruction issues (1)** → **Conflicting word limits**. Verified wording (new local, November 17):
- `From the instructions: “Your summary must be between 150 and 250 words.”`
- `From the instructions: “Length note: the same summary must be at least 300 words.”`
- `These limits apply to the same submission but cannot both be met: 150–250 words versus at least 300 words.`
- `Next: Ask your instructor which word limit applies before revising for length.`

> "It quotes both passages exactly, checked against the instructions text, gives one sentence of explanation, and tells the student to ask the instructor. It doesn't pick one of the limits for them."

**Action:** point at **Meet the word limit** under **Needs review**: `Draft: 155 words. The instructions state word limits that cannot both be met, so length was not judged.`

> "The count is still there, 155 words, but compliance is Needs review, because there's no right answer until the instructor clarifies."

**Action:** point at the limitation item (the model's wording varies).

> "The other checks still run as normal. Here the limitation is [read the status]."

Don't claim a particular status here. This exact input has not been run live before.

> "What it detects: two required word limits for the whole submission that can't both be met. What it deliberately doesn't call a conflict: a minimum plus a maximum, limits for different parts like an abstract versus the main text, a recommended length next to a hard maximum, and an explicit correction that replaces an earlier limit. If it can't tell which limit was replaced, it says the limit needs clarification instead of claiming a conflict. It doesn't look at other kinds of contradictions yet, like deadlines or citation styles. Our app has no separate rubric box, so both limits have to be in the instructions."

**Backup A, model fails.** If you see a red `Processing error`, untick **Required Content** and click **Check Assignment**. No model call is needed, and the Instruction issues box and word-count row appear the same way. Say:

> "The live connection didn't finish, so I'm running only the Python checks. The conflict check runs in Python, so this part doesn't depend on the model."

The grey line will read `Local-only evaluation: no AI model was called.` Say that aloud too.

**Backup B, app won't start.** Open `docs/images/05-instruction-issues-local.png`. Say: "This is a screenshot from a local run yesterday, without the AI connection."

**If the branch is missing and you're on `main`:** don't run the tricky case, because `main` doesn't have this feature and would just mark the draft Missing against the first limit. Open the two lines in `fixtures\readiness\instruction_conflicts\assignment_instructions_conflicting_limits.txt` if you have the file; otherwise read them from this script. Say: "The conflict check is on a branch that isn't available on this machine. This is the example input. What's built is the box with both passages and the ask-your-instructor step, and we can show it next time."

---

## Segment 4 (10:00–13:00): Taemoor covers the evidence

**Screen:** Taemoor shares (or Yassir switches to) https://github.com/muhammadahmadr1zwan/owl-chatbot/blob/main/experiments/output/web_app_cases.md

> "These are the saved October 27 live results. We wrote the expected answers before running anything. There are three synthetic drafts, complete, okay and weak, plus the okay draft after the revision Yassir just showed."

**Action:** scroll to each case heading and read its "Matches" line.

> "Complete draft: 5 of 6 matched, 35.7 seconds. Okay draft: 6 of 6, 19.3 seconds. That's the limitation trap. Weak draft: 5 of 6, 12.9 seconds. And the okay draft after adding the limitation: 6 of 6, 15.1 seconds, with the limitation changing to Present."
>
> "One honest note. After that run, we added two words to the keyword matcher we use to line up the model's labels with our expected list, 'importance' and 'significance'. We rescored the saved outputs. No expected answer changed."

**Action:** scroll to `draft_3_failing.txt`, row **Main findings**: `Present | “The study found that feedback helps students.”`

> "Here's a concrete mistake. For the weak draft, it marked main findings Present, quoting 'The study found that feedback helps students.' That sentence is really in the draft, so the quote check passed. But it's too vague to count as reporting the findings. We expected Missing or Needs review."
>
> "That's why a real quote isn't enough. Our validation proves the words exist in the draft. It doesn't prove the model read them correctly."

**Action:** scroll to `draft_1_complete.txt`, row **Explain why findings matter**: `Needs review`.

> "And the opposite on the complete draft: it asked for clearer implications even though the draft does say why the findings matter. That's too strict where the other was too lenient."

**Action:** open `experiments/output/instruction_conflict_cases.md` from the local checkout.

> "For the conflict check, we ran seven cases through the app yesterday: the ordinary assignment, the conflict you just saw, the example from our planning notes, 500 to 600 versus at least 800, and four look-alikes that shouldn't be flagged. All seven came out as expected, and 44 offline tests pass. Those runs were without the model. The conflict part is deterministic Python, so it doesn't need the model."
>
> "These are small, synthetic tests. They don't show general accuracy, and we haven't shown it beats a general chatbot."
>
> "The question for our next pass is which mistake matters most for students."

**Backup:** if GitHub won't load, open `experiments\output\web_app_cases.md` from the local checkout. It's the same file.

---

## Segment 5 (13:00–15:00): Taemoor closes

**Screen:** open `docs/project_log.md` from the local checkout (on the branch).

> "This is the running record you asked for: what we built, why, how it was tested, and what's left. We'll turn it into the final report in the last two weeks."
>
> "The fix we think matters most is how the checker judges evidence. A vague sentence like 'feedback helps students' shouldn't count as reporting findings. A concrete acceptance check: on the weak draft, findings comes back Missing or Needs review in three out of three live runs, without breaking the complete and okay drafts."
>
> "Would you rather we improve how the checker judges evidence, or expand the instruction-conflict check to another kind of requirement?"

**Write down his answer word for word.**

If there is time:

> "Is there any update on post-graduation Purdue resource access, or anything Muhammad should prepare for that discussion?"

Only ask for a status update. Don't describe any arrangement as agreed, and don't guess anyone's role.

> "Thank you. We'll send notes to Muhammad today."

---

## Short Q&A

**Does this grade drafts?**
"No. It only says whether each explicit requirement is Present, Missing, or Needs review, with evidence and one next step. There's no score and no grade prediction."

**What if the AI is unavailable?**
"The page shows a red processing error, and no content results. It never substitutes sample results. Word count and the conflict check are Python, so they still work. Without a key, content items are clearly marked as placeholders."

**Why are some checks disabled?**
"Organization, citations, and tone didn't have prompts we'd tested and trusted, so we turned them off rather than show unreliable output."

**Why is the second reviewer deferred?**
"In an earlier test, a second model changed a correct 'Missing' limitation to 'Needs review', and once quoted a sentence that wasn't in the draft. Until it's reliable, it stays out of the main path."

**Does this detect all contradictions?**
"No. Only required word limits for the whole submission that can't both be met. It doesn't count section lengths, and it doesn't check deadlines, formats, or citation styles. When precedence is unclear, it says the limit needs clarification instead of claiming a conflict."

**Have we shown it beats a general LLM?**
"No. We've tested three synthetic drafts plus a revision, and seven deterministic conflict cases. That's not a comparison with a general chatbot, and it's not proof of general accuracy."

**Can it use a rubric?**
"The web app has no separate rubric box yet. A rubric can be pasted into the instructions text."

---

## One-screen status (as of November 17, 2026)

| Item | Status | Evidence | Next owner |
|---|---|---|---|
| Upload or paste instructions and draft, editable extraction | Verified working (new local) | App run Nov 17; 44/44 offline tests | — |
| Word count in Python | Verified working (new local) | `experiments/output/instruction_conflict_cases.md` | — |
| Conflicting word limits: Instruction issues box | Verified working (new local, 7/7 cases) | Same file; `docs/images/05-instruction-issues-local.png` | Yassir shows live |
| Content checks via Purdue GenAI | Historical (Oct 27 live) | `experiments/output/web_app_cases.md`, `docs/images/03-results.png` | Yassir reruns live |
| Limitation Missing → Present after revision | Historical (Oct 27 live) | `docs/images/04-recheck.png` | Yassir reruns live |
| Conflict example through the live model | Not yet run live | First run is at the meeting | Yassir |
| Revised demo video (live) | Not recorded. A local-only recording exists only on the machine that made it | `demos/RECORDING_GUIDE.md`, "Revised demo" | Muhammad |
| Evidence-judgment fix (weak-draft findings) | Proposed | `docs/project_log.md` | Decided at meeting |
| Organization, citations, tone, second reviewer | Disabled | README "Limits" | Later work |
| Post-graduation access and mentorship | Unconfirmed; Dr. Uslu was emailing Ashley | — | Ask for status only |

---

## Notes to send back to Muhammad (fill in during the meeting)

- Which next fix Dr. Uslu chose (his words):
- Did the live ordinary run finish? Model time shown:
- Limitation status, first run and after the revision:
- Did the live conflict run finish? Limitation status in that run:
- Other feedback:
- Post-graduation access update (status only):
