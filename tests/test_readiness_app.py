"""Offline tests for readiness_app/server.py. The model call is replaced with a fixed reply; no API requests."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "readiness_app"))
import server  # noqa: E402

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

    def test_model_selection_env_override(self):
        with mock.patch.dict("os.environ", {"GENAI_API_KEY": "k", "OWL_AI_MODEL": "some-model"}, clear=True):
            self.assertEqual(server.ai_config(), (server.PURDUE_GENAI_BASE_URL, "k", "some-model"))
            self.assertEqual(server.resolve_model(), "some-model")


if __name__ == "__main__":
    unittest.main()
