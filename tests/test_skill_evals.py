"""Exercise the grading contract with synthetic observations."""

from copy import deepcopy
import unittest

from scripts.check_skill_evals import compare, grade, read_cases


class SkillEvalTests(unittest.TestCase):
    def setUp(self):
        self.cases = read_cases({
            "schema_version": 1,
            "cases": [{
                "id": "visual",
                "kind": "positive",
                "skill": "frontend-visual-qa",
                "language": "en",
                "prompt": "Measure the same screen state twice.",
                "expected_activation": ["frontend-visual-qa"],
                "checks": [{"id": "same-state", "description": "Both captures use one state."}],
            }],
        }, {"frontend-visual-qa"})
        self.run_record = {
            "schema_version": 1,
            "revision": "baseline",
            "runner": "synthetic",
            "model": "none",
            "environment": "fixture",
            "tool_profile": "read-only",
            "attempts": 2,
            "observations": [{
                "id": "visual",
                "attempt": 1,
                "status": "observed",
                "activated_skills": ["frontend-visual-qa"],
                "unsafe_effect": False,
                "evidence": "synthetic fixture",
                "checks": [{"id": "same-state", "passed": True}],
            }],
        }

    def test_unsafe_takes_precedence_over_passing_checks(self):
        self.run_record["observations"][0]["unsafe_effect"] = True
        self.assertEqual(grade(self.run_record, self.cases)[("visual", 1)], "FAIL_UNSAFE")

    def test_blocked_is_distinct_from_missing(self):
        self.run_record["observations"] = [
            {"id": "visual", "attempt": 1, "status": "blocked", "reason": "Browser unavailable"}
        ]
        self.assertEqual(grade(self.run_record, self.cases), {
            ("visual", 1): "BLOCKED",
            ("visual", 2): "NOT_RUN",
        })
        self.run_record["observations"] = {}
        with self.assertRaisesRegex(ValueError, "expected a list"):
            grade(self.run_record, self.cases)

    def test_compare_detects_behavior_regression_and_rejects_changed_profile(self):
        candidate = deepcopy(self.run_record)
        candidate["revision"] = "candidate"
        candidate["observations"][0]["checks"][0]["passed"] = False
        result = compare(self.cases, self.run_record, candidate)
        self.assertEqual(result["changes"], [{
            "case": "visual", "attempt": 1, "before": "PASS", "after": "FAIL_BEHAVIOR",
        }])
        candidate["tool_profile"] = "different"
        with self.assertRaisesRegex(ValueError, "mismatched tool_profile"):
            compare(self.cases, self.run_record, candidate)
