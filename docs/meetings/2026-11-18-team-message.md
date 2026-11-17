# Draft message to Yassir and Taemoor (not sent)

Send only after the branch below is pushed to GitHub.

---

Hi Yassir and Taemoor,

I can't make tomorrow's (Nov 18) meeting with Dr. Uslu. Everything you need is in the repo, so you won't need my laptop or our chat.

**Roles**
- Yassir: opening (0–2 min), the live ordinary demo (2–7), and the conflicting-word-limits demo (7–10).
- Taemoor: evidence from the saved Oct 27 results (10–13) and the close, including the one question for Dr. Uslu (13–15). Please write down his answer word for word.

**Get the code:** `git fetch origin` then `git checkout cursor/meeting-2026-11-18-handoff-04b0` in your clone of https://github.com/muhammadahmadr1zwan/owl-chatbot. The script is `docs/meetings/2026-11-18-presenter-script.md` on that branch. It has the exact words, clicks, files, and backups.

**Rehearse (about 5 minutes, on your own laptop):**
1. `py -m pip install -r readiness_app\requirements.txt`
2. `notepad .env` in the repo root, then add `GENAI_API_KEY=` followed by **your own** Purdue GenAI key. Please don't use mine, and never show `.env` or the server terminal on screen.
3. `cd readiness_app`, then `py server.py`. Open http://127.0.0.1:8000/ and check that the line above Check Assignment names `llama3.3:70b`.
4. Run Segments 2 and 3 of the script once.
5. Open the backup tabs listed in the script's checklist.

**Backups that are already on GitHub main**
- Screenshots: https://github.com/muhammadahmadr1zwan/owl-chatbot#screenshots
- Saved Oct 27 results: https://github.com/muhammadahmadr1zwan/owl-chatbot/blob/main/experiments/output/web_app_cases.md

If the model fails during the conflict demo, untick Required Content and run again. The conflict check is Python and doesn't need the model.

Please send me the decision and notes right after. There's a short template at the end of the script.

Thanks!
Muhammad
