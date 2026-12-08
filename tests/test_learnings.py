import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import learnings  # noqa: E402


def entry(**over):
    e = {"_line": 1, "id": "lrn-2026-12-07-x", "title": "t", "status": "proposed", "kind": "pitfall",
         "scope": {"skills": ["security-audit"], "projects": ["tilinto"]}, "claim": "c",
         "provenance": {"source_type": "session"}, "evidence": [{"n": 1}], "validation": {"method": "m", "result": None},
         "limitations": "l", "review_by": "2027-01-01"}
    e.update(over)
    return e


class LedgerTest(unittest.TestCase):
    def test_repository_ledger_is_valid(self):
        self.assertEqual(learnings.problems(learnings.load()), [])

    def test_valid_entry(self):
        self.assertEqual(learnings.problems([entry()]), [])

    def test_proposed_cannot_claim_every_project(self):
        self.assertTrue(learnings.problems([entry(scope={"skills": [], "projects": ["all"]})]))

    def test_promoted_needs_validation_and_target(self):
        errs = learnings.problems([entry(status="promoted")])
        self.assertTrue(any("validation.result" in e for e in errs))
        self.assertTrue(any("promoted_to" in e for e in errs))

    def test_unknown_skill_and_key_rejected(self):
        errs = learnings.problems([entry(scope={"skills": ["nope"], "projects": ["x"]}, extra=1)])
        self.assertTrue(any("unknown skill" in e for e in errs))
        self.assertTrue(any("unknown keys" in e for e in errs))

    def test_validated_needs_a_domain_appropriate_kind_not_a_test(self):
        v = {"method": "m", "result": "r"}
        self.assertTrue(any("validation.kind" in e for e in learnings.problems([entry(status="validated", validation=v)])))
        ok = entry(status="validated", validation=dict(v, kind="blind-visual-review"))
        self.assertEqual(learnings.problems([ok]), [])
        self.assertTrue(learnings.problems([entry(validation=dict(v, kind="vibes"))]))

    def test_unknown_agent_rejected(self):
        errs = learnings.problems([entry(scope={"agents": ["nope"], "projects": ["x"]})])
        self.assertTrue(any("unknown agent" in e for e in errs))

    def test_find_filters_and_brief_marks_unvalidated(self):
        import argparse
        a = argparse.Namespace(project="tilinto", skill=None, agent=None, kind=None, domain=None,
                               text="mixes rows", usable=False, brief=True)
        es = [entry(claim="new rows mixes in", provenance={"source_type": "branch", "ref": "abc"}),
              entry(id="lrn-2026-12-07-y", claim="unrelated")]
        hits = learnings.find(es, a)
        self.assertEqual([h["id"] for h in hits], ["lrn-2026-12-07-x"])
        self.assertIn("unvalidated", learnings.brief(hits))
        a.usable = True
        self.assertEqual(learnings.find(es, a), [])


if __name__ == "__main__":
    unittest.main()
