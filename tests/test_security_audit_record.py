"""Offline cases for the standalone evidence validator."""
import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/security-audit/scripts/validate_audit.py"
spec = importlib.util.spec_from_file_location("validate_audit", SCRIPT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SecurityAuditRecordTests(unittest.TestCase):
    def setUp(self):
        self.unit = {
            "id": "C-1", "surface": "API", "boundary": "tenant",
            "control": "read authorization", "status": "reviewed", "evidence": "src/api.py:5"
        }
        self.finding = {
            "id": "F-1", "coverage_id": "C-1", "title": "Verify owner check",
            "status": "needs_validation", "location": "src/api.py:5", "evidence": "Code inspection",
            "recommendation": "Review authorization decision", "severity": "high", "confidence": "low"
        }
        self.record = {
            "schema_version": 1, "source_ref": "fixture", "scope": ["src"],
            "coverage": [self.unit], "findings": [self.finding]
        }

    def test_candidate_is_valid_without_independent_review(self):
        self.assertEqual(audit.validate(self.record), [])

    def test_confirmed_requires_independent_evidence(self):
        self.finding["status"] = "confirmed"
        self.assertTrue(any("independent_review" in e for e in audit.validate(self.record)))
        self.finding["independent_review"] = {
            "reviewer": "review fixture", "method": "static_review", "evidence": "review-1"
        }
        self.assertEqual(audit.validate(self.record), [])
        self.unit.update(status="blocked", reason="Fixture unavailable")
        self.assertTrue(any("reviewed coverage" in e for e in audit.validate(self.record)))

    def test_v2_links_review_and_retest_to_explicit_evidence(self):
        self.record["schema_version"] = 2
        self.finding.update(status="confirmed", collector="author", evidence_id="E-1")
        self.finding["independent_review"] = {
            "reviewer": "AUTHOR", "method": "static_review", "evidence": "reviewed code",
            "source_ref": "different revision", "evidence_id": "E-1",
        }
        errors = audit.validate(self.record)
        self.assertTrue(any("must differ from the collector" in error for error in errors))
        self.assertTrue(any("must match the audited revision" in error for error in errors))
        self.assertTrue(any("must differ from initial evidence" in error for error in errors))
        self.finding["independent_review"].update(reviewer="reviewer", source_ref="fixture", evidence_id="E-2")
        self.finding["retest"] = {"source_ref": "fix", "evidence_id": "E-3", "result": "passed"}
        self.assertEqual(audit.validate(self.record), [])

    def test_bad_links_and_duplicate_ids_are_rejected(self):
        self.finding["coverage_id"] = ["invalid"]
        self.record["coverage"].append(dict(self.unit))
        issues = audit.validate(self.record)
        self.assertTrue(any("unknown coverage" in e for e in issues))
        self.assertTrue(any("duplicate" in e for e in issues))

    def test_duplicate_json_properties_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON property"):
            audit.unique_object([("status", "blocked"), ("status", "reviewed")])

    def test_unreviewed_unit_needs_reason(self):
        self.unit["status"] = "blocked"
        self.assertTrue(any("reason" in e for e in audit.validate(self.record)))
        self.unit["reason"] = "Role not provided"
        self.assertEqual(audit.validate(self.record), [])
