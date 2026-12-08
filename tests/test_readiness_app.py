"""Offline tests for readiness_app/server.py. The model call is replaced with a fixed reply; no API requests."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "readiness_app"))
import server  # noqa: E402

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "readiness"

INSTRUCTIONS = ("Your summary must be between 150 and 250 words.\n"
                "1. Identify the article's authors and publication year in the first sentence.\n"
                "4. State at least one limitation of the study.")
DRAFT = "Lee and Ortiz (2023) looked at feedback. All participants were in one course at one university."


def reply(results, summary="One fix needed."):
    return {"summary": summary, "results": results}, "test-model", 1.2


def item(rid, requirement, quote, status, evidence="", explanation="x", action="Do y."):
    return {"id": rid, "check": "checkContent", "requirement": requirement, "instruction_quote": quote,
            "status": status, "evidence": evidence, "explanation": explanation, "next_action": action}


def run(results, checks=("checkWordCount", "checkContent"), draft=DRAFT, instructions=INSTRUCTIONS):
    with mock.patch.object(server, "ai_ready", return_value=True), \
         mock.patch.object(server, "ai_results", return_value=reply(results)):
        return server.evaluate({"instructions": instructions, "draft": draft, "checks": list(checks)})


class WordCount(unittest.TestCase):
    def test_range_from_instructions(self):
        out = run([item("R1", "Authors and year first", "Identify the article's authors", "Present", "Lee and Ortiz (2023) looked at feedback.")])
        wc = next(r for r in out["results"] if r["check"] == "checkWordCount")
        self.assertEqual(wc["status"], "Missing")
        self.assertIn("16 words", wc["explanation"])
        self.assertEqual(wc["source"], "Python word count")

    def test_no_limit_is_not_evaluated(self):
        rows = server.local_checks("Write about feedback.", DRAFT, {"checkWordCount"})
        self.assertEqual(rows[0]["status"], "Not evaluated")


LIMITATION = "4. State at least one limitation of the study."


def word_row(instructions, draft=DRAFT):
    out = run([item("R4", "State a limitation", "State at least one limitation of the study", "Missing")],
              draft=draft, instructions=instructions)
    return next(r for r in out["results"] if r["check"] == "checkWordCount"), out


class InstructionIssues(unittest.TestCase):
    def test_incompatible_limits_are_a_conflict_and_content_still_runs(self):
        text = "Write 500–600 words.\nThe same submission must be at least 800 words.\n" + LIMITATION
        wc, out = word_row(text)
        self.assertEqual(wc["status"], "Needs review")
        self.assertIn("16 words", wc["explanation"])
        [issue] = out["instruction_issues"]
        self.assertEqual(issue["kind"], "conflict")
        self.assertEqual(issue["passages"], ["Write 500–600 words.", "The same submission must be at least 800 words."])
        self.assertTrue(all(p in text for p in issue["passages"]))
        self.assertIn("instructor", issue["next_action"])
        self.assertEqual(next(r for r in out["results"] if r["id"] == "R4")["status"], "Missing")

    def test_demo_fixture_conflict(self):
        text = (FIX / "instruction_conflicts" / "assignment_instructions_conflicting_limits.txt").read_text(encoding="utf-8")
        wc, out = word_row(text, draft=(FIX / "draft_2_okay.txt").read_text(encoding="utf-8"))
        self.assertEqual(wc["status"], "Needs review")
        self.assertIn("155 words", wc["explanation"])
        self.assertEqual(out["instruction_issues"][0]["passages"],
                         ["Your summary must be between 150 and 250 words.",
                          "Length note: the same summary must be at least 300 words."])

    def test_compatible_minimum_and_maximum(self):
        wc, out = word_row("Your essay must be at least 10 words. It must be no more than 20 words.\n" + LIMITATION)
        self.assertEqual(wc["status"], "Present")
        self.assertIn("10–20", wc["explanation"])
        self.assertEqual(out["instruction_issues"], [])

    def test_abstract_and_main_text_limits_are_not_a_conflict(self):
        wc, out = word_row("The abstract must be at most 150 words.\nThe main text must be between 2,000 and 2,500 words.\n" + LIMITATION)
        self.assertEqual(wc["status"], "Not evaluated")
        self.assertIn("applies to the abstract", wc["explanation"])
        self.assertEqual(out["instruction_issues"], [])

    def test_recommendation_does_not_conflict_with_mandatory_maximum(self):
        wc, out = word_row("We recommend at most 5 words. Your summary must not exceed 20 words.\n" + LIMITATION)
        self.assertEqual(wc["status"], "Present")
        self.assertIn("at most 20", wc["explanation"])
        self.assertIn("recommended", wc["explanation"])
        self.assertEqual(out["instruction_issues"], [])

    def test_explicit_replacement_uses_the_later_limit(self):
        wc, out = word_row("Write 500–600 words.\nCorrection: the submission must be between 10 and 20 words instead.\n" + LIMITATION)
        self.assertEqual(wc["status"], "Present")
        self.assertEqual([i["kind"] for i in out["instruction_issues"]], ["replaced"])

    def test_unclear_precedence_is_not_called_a_conflict(self):
        for text in ("Write 500–600 words.\nThe earlier limit was replaced. The submission must be at least 800 words.",
                     "Write 500–600 words. Your revised draft must be at least 800 words."):
            wc, out = word_row(text + "\n" + LIMITATION)
            self.assertEqual(wc["status"], "Needs review")
            self.assertEqual([i["kind"] for i in out["instruction_issues"]], ["unclear"])

    def test_mandatory_wording_is_not_mistaken_for_advice_or_a_minimum(self):
        self.assertEqual(server.word_rule("Students may not exceed 600 words.")[0], (None, 600))
        self.assertEqual(server.word_rule("Write no more than 600 words.")[0], (None, 600))
        self.assertEqual(server.word_rule("Write fewer than 300 words. Write no fewer than 400 words.")[0], "conflict")

    def test_issue_with_unverifiable_passage_is_dropped(self):
        with mock.patch.object(server, "quote_exists", side_effect=lambda text, quote: False):
            out = server.evaluate({"instructions": "Write 500–600 words.\nYou must write at least 800 words.",
                                   "draft": DRAFT, "checks": ["checkWordCount"]})
        self.assertEqual(out["instruction_issues"], [])


class ModelValidation(unittest.TestCase):
    def test_verified_present_is_kept_and_has_no_next_action(self):
        out = run([item("R1", "Authors and year first", "Identify the article's authors and publication year",
                        "Present", "Lee and Ortiz (2023) looked at feedback.")])
        r = next(r for r in out["results"] if r["id"] == "R1")
        self.assertEqual(r["status"], "Present")
        self.assertEqual(r["next_action"], "")
        self.assertEqual(out["model"], "test-model")
        self.assertEqual(out["summary"], "One fix needed.")

    def test_invented_draft_quote_downgrades_present(self):
        out = run([item("R4", "State a limitation", "State at least one limitation of the study",
                        "Present", "One limitation is the small sample.")])
        r = next(r for r in out["results"] if r["id"] == "R4")
        self.assertEqual(r["status"], "Needs review")
        self.assertEqual(r["evidence"], "")
        self.assertTrue(any("could not be found in the draft" in n for n in out["notes"]))

    def test_untraceable_requirement_is_not_missing(self):
        out = run([item("R9", "Include three sources", "Use at least three sources", "Missing")])
        r = next(r for r in out["results"] if r["id"] == "R9")
        self.assertEqual(r["status"], "Needs review")
        self.assertEqual(r["instruction_quote"], "")

    def test_model_length_requirements_are_dropped(self):
        out = run([item("R0", "Write 150-250 words", "between 150 and 250 words", "Present", "Lee and Ortiz (2023) looked at feedback."),
                   item("R1", "Authors and year first", "Identify the article's authors", "Present", "Lee and Ortiz (2023) looked at feedback.")])
        self.assertNotIn("R0", [r["id"] for r in out["results"]])

    def test_no_usable_findings_is_an_error(self):
        with self.assertRaises(ValueError):
            run([{"bad": "shape"}])

    def test_model_failure_is_reported_not_replaced(self):
        with mock.patch.object(server, "ai_ready", return_value=True), \
             mock.patch.object(server, "ai_results", side_effect=ValueError("Model request failed after 2 attempts (TimeoutError).")):
            with self.assertRaisesRegex(ValueError, "Model request failed"):
                server.evaluate({"instructions": INSTRUCTIONS, "draft": DRAFT, "checks": ["checkContent"]})


class Controls(unittest.TestCase):
    def test_disabled_checks_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Select at least one check"):
            server.evaluate({"instructions": INSTRUCTIONS, "draft": DRAFT, "checks": ["checkTone", "checkCitations"]})

    def test_without_model_content_is_labeled_placeholder(self):
        with mock.patch.object(server, "ai_ready", return_value=False):
            out = server.evaluate({"instructions": INSTRUCTIONS, "draft": DRAFT, "checks": ["checkContent"]})
        self.assertFalse(out["ai_enabled"])
        self.assertEqual(out["model"], "")
        self.assertTrue(all(r["status"] == "Needs review" for r in out["results"]))

    def test_without_model_titles_and_lead_ins_are_not_requirements(self):
        text = (FIX / "assignment_instructions.txt").read_text(encoding="utf-8")
        with mock.patch.object(server, "ai_ready", return_value=False):
            out = server.evaluate({"instructions": text, "draft": DRAFT, "checks": ["checkContent"]})
        reqs = [r["requirement"] for r in out["results"]]
        self.assertFalse(any(r.startswith("Assignment:") or r.endswith(":") for r in reqs), reqs)
        self.assertIn("State at least one limitation of the study.", reqs)

    def test_model_selection_env_override(self):
        with mock.patch.dict("os.environ", {"GENAI_API_KEY": "k", "OWL_AI_MODEL": "some-model"}, clear=True):
            self.assertEqual(server.ai_config(), (server.PURDUE_GENAI_BASE_URL, "k", "some-model"))
            self.assertEqual(server.resolve_model(), "some-model")


class Startup(unittest.TestCase):
    """The .env file and key problems seen when teammates set up the app on Windows."""

    def load(self, raw):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / "readiness_app"
            app.mkdir()
            (Path(tmp) / ".env").write_bytes(raw)
            with mock.patch.object(server, "ROOT", app), mock.patch.dict("os.environ", {}, clear=True), \
                 mock.patch("builtins.print"):
                server.load_env_files()
                return server.os.environ.get("GENAI_API_KEY")

    def test_env_utf8(self):
        self.assertEqual(self.load(b"GENAI_API_KEY=abc123\n"), "abc123")

    def test_env_utf8_with_bom(self):
        self.assertEqual(self.load(b"\xef\xbb\xbfGENAI_API_KEY=abc123\n"), "abc123")

    def test_env_utf16_from_powershell_echo(self):
        self.assertEqual(self.load("GENAI_API_KEY=abc123\r\n".encode("utf-16")), "abc123")

    def test_env_unreadable_does_not_crash(self):
        self.assertIsNone(self.load(b"\xff\x00\xd8GENAI"))

    def resolve(self, error):
        with mock.patch.dict("os.environ", {"GENAI_API_KEY": "k"}, clear=True), \
             mock.patch.object(server, "urlopen", side_effect=error), mock.patch("builtins.print"):
            self.assertEqual(server.resolve_model(), "")
            return server.AI_PROBLEM

    def test_rejected_key_says_so(self):
        err = server.HTTPError("u", 401, "Unauthorized", {}, None)
        self.assertIn("rejected the API key", self.resolve(err))

    def test_unreachable_service_says_so(self):
        self.assertIn("Could not reach Purdue GenAI", self.resolve(server.URLError("down")))

    def test_missing_key_says_so(self):
        with mock.patch.dict("os.environ", {}, clear=True), mock.patch("builtins.print"):
            server.resolve_model()
        self.assertIn("No GENAI_API_KEY", server.AI_PROBLEM)


if __name__ == "__main__":
    unittest.main()
