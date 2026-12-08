# Final submission handoff (December 8, 2026)

**Deadline: Sunday, December 13, 2026.** Required: (1) source code on GitHub, shared with Dr. Uslu; (2) a 3–5 page report with the sections Abstract; Introduction; Methodology; Results; Conclusions, limitations, and future work. Optional: (3) a ~30-second screen-recorded pitch video.

**Submission:** Muhammad emails Dr. Uslu on December 8 with the repository link, the report PDF and the pitch video attached (draft email below). The November 18-style team presentation was cancelled; nobody presents.

## GitHub status (exact)

| | Where | State |
|---|---|---|
| Repository | https://github.com/muhammadahmadr1zwan/owl-chatbot | Public, so the link is enough for Dr. Uslu to read it. Collaborators: `muhammadahmadr1zwan`, `2KTay`. |
| GitHub `main` | pushed December 8 | Fast-forwarded to `final-submission-2026-12`: conflict check, December 8 fixes, report, results, this file. |
| GitHub `final-submission-2026-12` | pushed December 8 | Same commits as `main`. |
| GitHub `cursor/meeting-2026-11-18-handoff-04b0` | `c419c7b` (November 17) | November 18 meeting version. |

### Review and push (done December 8; kept for reference)

```powershell
cd C:\Users\Ahmad\owl-chatbot-nov18
git status                                   # expect: clean
git log --oneline main..final-submission-2026-12
git diff --stat main..final-submission-2026-12
git ls-files | Select-String "\.env$"        # expect: no output (.env is gitignored)
git push -u origin final-submission-2026-12  # publishes the branch only
```

Then make it the version Dr. Uslu sees by default, either with a pull request:

```powershell
gh pr create --base main --head final-submission-2026-12 --title "Final submission (December 2026)" --body "Final report in docs/report/, handoff in docs/final_handoff.md."
gh pr merge --merge                          # after a teammate has looked at it
```

or directly (fast-forward, no merge commit):

```powershell
git checkout main
git pull --ff-only origin main
git merge --ff-only final-submission-2026-12
git push origin main
git checkout final-submission-2026-12
```

Sharing with Dr. Uslu: the repository is public, so the link is enough to read it.

## Tested revision and what was verified

Code under test: `a89ac0f` (server and page unchanged since). Docs, report and results were added afterwards. The fresh-clone check below used `782d985`; later commits change only documentation.

| Check | Result | Evidence |
|---|---|---|
| Fresh clone + clean venv + `pip install -r readiness_app\requirements.txt` | Installs; server starts | Run on `782d985` in `%TEMP%\owl_final` |
| Start without a key | Page loads (200); page says "No GENAI_API_KEY found in the .env file in the repository root." | same |
| Start with a key | `AI checker: https://genai.rcac.purdue.edu/api - model llama3.3:70b`; `/api/health` ai_enabled true | same |
| Offline unit tests, clean venv | 28/28 (`tests.test_readiness_app`); 52/52 with the legacy requirements also installed | — |
| Conflict cases, no model | 7/7 | `experiments/output/instruction_conflict_cases_2026-12-08_local.md` |
| Input and failure cases | 9/9 | `experiments/output/edge_cases_2026-12-08_local.md` |
| Browser workflow (Playwright), no model | 9/9, incl. simulated model failure | `experiments/output/browser_check_2026-12-08_local.md` + screenshots |
| Live Purdue GenAI, ~12:50–13:08 ET | All 4 drafts timed out (`/models` fine in 0.3 s, chat timed out at 180 s) | `experiments/output/web_app_cases_2026-12-08_live_timeout.md` |
| Live run 1, 13:26 | complete, okay: timed out; weak 4/6; revision 6/6 | `experiments/output/web_app_cases_2026-12-08_live_partial.md` |
| Live run 2, 13:30 | complete 5/6; okay 6/6; weak 4/6; revision timed out | `experiments/output/web_app_cases_2026-12-08_live_run2.md` |
| Live conflict cases, 13:43 | 3 answered and matched; 4 timed out | `experiments/output/instruction_conflict_cases_2026-12-08_live_partial.md` |

Every live status returned on December 8 equals the October 27 status. The weak-draft 4/6 (October 27: 5/6) is a scoring miss: the model named the requirement "Explain findings' relevance", which no matcher keyword covers; its status, Needs review, is acceptable. The matcher was not changed.

Notes for anyone repeating this:
- Passing the local tests does not show that the live AI connection works. Check `/api/health` and run one live check.
- The conflicting-limits case is an intentional test. "Ask your instructor" with both passages is the expected result, not a bug.
- A model timeout returns no results at all, including word count. Wait a minute and check again.

## Commands

Windows PowerShell and macOS/Linux setup, the startup-message table, and the test and evaluation commands are in the repository `README.md` ("Run it"). Short version (Windows, from the repository root):

```powershell
py -m pip install -r readiness_app\requirements.txt
notepad .env            # GENAI_API_KEY=your-own-key
cd readiness_app
py server.py            # then open http://127.0.0.1:8000/
```

## Report

- `docs/report/Purdue_OWL_Academic_Assistant_Final_Report.pdf` (4 pages, Calibri 11 pt, 1-inch margins, references included) and `.docx`.
- Source of the text: `docs/report/build_report.py`. To change the report, edit the text there and run `py docs\report\build_report.py` on a Windows machine with Word (needs `py -m pip install python-docx matplotlib pywin32 pymupdf`). It prints the page count and fails if it is not 3–5. If you edit the `.docx` by hand instead, export the PDF again and do not rerun the script (it would overwrite your edits).
- Remaining edits (optional): course number or submission line under the title, if Dr. Uslu wants one; check every number in Tables 1 and 2 against the files named in the Results section.

## Evidence locations

- Historical (do not regenerate): `experiments/output/web_app_cases.md` (October 27, 20:32, 22/24), `web_app_cases_run_2018.md`, `web_app_cases_timeout_run_1947.md`, `instruction_conflict_cases.md` (November 17, local).
- December 8: `experiments/output/*_2026-12-08_*` (names say live, live_partial, live_run2, live_timeout, or local).
- Expected findings, written before any run: `fixtures/readiness/expected_findings_web_app.json`, `fixtures/readiness/instruction_conflicts/cases.json`.
- Screenshots: `docs/images/`, `experiments/output/browser_check_2026-12-08_local/`.

## Videos

**December 8 pitch (submitted):** `demos/pitch_2026-12-08.mp4` (30 s, 1080p, also copied to Muhammad's Downloads folder), recorded by `py experiments\record_pitch.py` with the server running. It follows the script below. The ordinary check is a live Purdue GenAI run (`llama3.3:70b`); the model wait is cut and the caption gives its length. The conflict part is Word Count only, which calls no model, and its badge says so. The voice-over is Windows text-to-speech. `demos/pitch_2026-12-08.json` records the model, the wait and the kept spans.

Older videos are outside git:
- `C:\Users\Ahmad\owl-chatbot\demos\assignment_readiness_demo.mp4`: October 27 live demo (2:34), also linked in the README. It shows the October 27 version (no conflict check).
- `C:\Users\Ahmad\owl-chatbot\demos\assignment_readiness_instruction_conflicts.mp4`: provenance not confirmed (possibly the November 3 attempt). Do not cite it until someone watches it and checks the date.
- The November 17 local-only conflict video named in `demos/README.md` was not found on this laptop.

Recording guide: `demos/RECORDING_GUIDE.md`. Save new videos under `demos/` with a new dated name (for example `demos/pitch_2026-12-1X.mp4`); never overwrite an existing file; videos stay out of git.

### 30-second pitch: script

`experiments/record_pitch.py` records it automatically and refuses to run without a live model. To record by hand instead, use Windows Game Bar (Win+Alt+R) or OBS, and label the clip "local mode, no AI model" on screen if `/api/health` does not show `ai_enabled: true`.

| Time | On screen | Voice-over |
|---|---|---|
| 0–5 s | Assignment instructions next to a draft | "Before you submit, does your draft actually do everything the assignment asks?" |
| 5–15 s | Upload `fixtures/readiness/assignment_instructions.txt` and `draft_2_okay.txt`, click Check Assignment, results appear | "The Purdue OWL Academic Assistant checks each requirement. It says Present, Missing, or Needs review, quotes your draft, and suggests one next step." |
| 15–25 s | Paste `fixtures/readiness/instruction_conflicts/assignment_instructions_conflicting_limits.txt`, Word Count only, check; Instruction issues box with both passages | "If the instructions contradict themselves, it shows both passages and tells you to ask your instructor, instead of guessing." |
| 25–30 s | Results page, title card | "Word counts are computed exactly, and model findings must quote the draft. It's a readiness check, not a grade." |

Do not claim guaranteed grades, perfect accuracy, real users, or that it beats other tools.

## Remaining tasks and owners

| Owner | Task | By |
|---|---|---|
| Muhammad | Send the submission email below (repository link, report PDF and pitch video attached) and the team message. | December 8 |
| Yassir | Pull `main`, run the app on your laptop with your own key, one live check. Report any startup message (the README table says what each means). | December 11 |
| Taemoor | Read the report once more (4 pages; Tables 1–2 against the files named in Results). If Dr. Uslu asks for changes, edit `docs/report/build_report.py` and rebuild. | If asked |

Purdue GenAI access after graduation is unresolved; it is not needed for the submission.

## Draft team message (not sent)

> Hi Yassir and Taemoor,
>
> The final version is on GitHub `main`, and I sent the submission to Dr. Uslu tonight: the repository link, the 4-page report (`docs/report/Purdue_OWL_Academic_Assistant_Final_Report.pdf`) and a 30-second pitch video. `docs/final_handoff.md` lists what was tested. Since the meeting was cancelled, there's nothing to present.
>
> - Yassir: when you have a minute, pull `main`, run the app with your own key (README → "Run it"), do one live check, and tell me any message you see at startup. The page now says why the AI checker is not available.
> - Taemoor: if Dr. Uslu asks for report changes, the text is in `docs/report/build_report.py`.
>
> Purdue GenAI was timing out on and off on December 8. If a check shows "Processing error", wait a minute and try again. That's expected and nothing is faked.
>
> I'm away from December 9.
>
> Thanks!
> Muhammad

## Submission email to Dr. Uslu (Muhammad sends it)

> Subject: Purdue OWL Academic Assistant: final submission
>
> Dear Dr. Uslu,
>
> Our final submission for the Purdue OWL Academic Assistant:
>
> - Source code: https://github.com/muhammadahmadr1zwan/owl-chatbot (branch `main`). Setup instructions for Windows and macOS/Linux are in the README.
> - Report (4 pages): attached, and in the repository at `docs/report/Purdue_OWL_Academic_Assistant_Final_Report.pdf`.
> - 30-second pitch video: attached.
>
> The app checks a draft against an assignment's explicit requirements using Purdue GenAI, computes word counts in Python, and flags conflicting word limits. The evaluation is small and synthetic, and the report describes its limits, including the Purdue GenAI timeouts we saw on December 8.
>
> Best regards,
> Muhammad Ahmad Rizwan, Yassir Khalaf, Taemoor Hasan
