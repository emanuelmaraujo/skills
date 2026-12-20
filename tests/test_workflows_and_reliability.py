"""Regression tests for Skills Ecosystem Reliability & Orchestration V3.

Covers:
  - Declarative workflow manifest validation (workflows/*.json)
  - Compaction-resilient state persistence & resume (scripts/workflows.py)
  - Deterministic failure detection: partial activation (Learning OS incident),
    skipped mandatory stages, out-of-order execution, missing references,
    unverified self-report claims vs event log, missing evidence files,
    blocked independent review, and over-activation on micro tasks
  - Upgraded doctor diagnostics, profile recommender (read-only), and reference linter
  - Blind paired evaluation packet isolation (evals/quality_rubric.py)
"""
from __future__ import annotations

import json
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "evals"))
sys.path.insert(0, str(ROOT / "evals" / "checks"))

import skills  # noqa: E402
import workflows as wf  # noqa: E402
import workflow_check  # noqa: E402
import quality_rubric  # noqa: E402


class WorkflowManifestTests(unittest.TestCase):
    def test_all_workflow_manifests_validate(self):
        errs = wf.validate_manifests()
        self.assertEqual(errs, [], errs)
        ms = wf.load_manifests()
        self.assertGreaterEqual(len(ms), 5)
        self.assertIn("web-product", ms)
        self.assertIn("learn", ms["web-product"]["surface_modes"])


class WorkflowPersistenceAndGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = pathlib.Path(self.tmp.name) / "ws"
        self.ws.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def _write_file(self, rel: str, content: str) -> None:
        p = self.ws / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    def test_happy_path_web_product_learn_passes_with_event_log_cross_check(self):
        wf.init_workflow("web-product", "product", "Caderno Vivo app", self.ws, surface_mode="learn", task_id="t1")
        for sk in ("web-design-orchestrator", "design-system-architect", "premium-dashboard-builder", "frontend-visual-qa"):
            wf.main(["record-skill", sk, "--workspace", str(self.ws), "--task-id", "t1"])
        for rf in (
            "design-system-architect/system-craft.md",
            "design-system-architect/interface-craft.md",
            "premium-dashboard-builder/operational-craft.md",
            "frontend-visual-qa/aesthetic-critique.md",
        ):
            wf.main(["record-ref", rf, "--workspace", str(self.ws), "--task-id", "t1"])

        self._write_file("tokens.css", ":root { --bg: #fff; }\n")
        self._write_file("index.html", "<!doctype html><main style='font-variant-numeric:tabular-nums'>var(--bg) revelar vazio focus-visible prefers-reduced-motion pointer: fine</main>" + "x" * 200)
        self._write_file("qa/report.md", "# Visual QA Report\nDesktop 1440px and Mobile 390px verified with 0 overflow and clean contrast.\n")
        self._write_file("qa/review.json", json.dumps({"agent": "visual-critic", "status": "DONE", "result": []}))

        wf.update_stage(self.ws, "t1", "scope-and-classify", "done")
        wf.update_stage(self.ws, "t1", "design-system", "done", evidence=["tokens.css"])
        wf.update_stage(self.ws, "t1", "build-interface", "done", evidence=["index.html"])
        wf.update_stage(self.ws, "t1", "rendered-visual-qa", "done", evidence=["qa/report.md"])
        wf.main(["record-review", "--agent", "visual-critic", "--status", "done",
                 "--verdict", "APPROVE", "--evidence", "qa/review.json", "--workspace", str(self.ws), "--task-id", "t1"])
        wf.update_stage(self.ws, "t1", "independent-review", "done", evidence=["qa/review.json"])
        wf.update_stage(self.ws, "t1", "refine-and-final-validate", "done", evidence=["qa/report.md"])

        # Synthetic truthful JSONL event log matching all loaded skills, refs, and delegation
        log = self.ws / "run.jsonl"
        events = [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "web-design-orchestrator"}},
            {"type": "tool_use", "name": "Skill", "input": {"skill": "design-system-architect"}},
            {"type": "tool_use", "name": "Read", "input": {"path": "skills/design-system-architect/references/system-craft.md"}},
            {"type": "tool_use", "name": "Read", "input": {"path": "skills/design-system-architect/references/interface-craft.md"}},
            {"type": "tool_use", "name": "Skill", "input": {"skill": "premium-dashboard-builder"}},
            {"type": "tool_use", "name": "Read", "input": {"path": "skills/premium-dashboard-builder/references/operational-craft.md"}},
            {"type": "tool_use", "name": "Skill", "input": {"skill": "frontend-visual-qa"}},
            {"type": "tool_use", "name": "Read", "input": {"path": "skills/frontend-visual-qa/references/aesthetic-critique.md"}},
            {"type": "tool_use", "name": "Agent", "input": {"subagent_type": "visual-critic"}},
        ]
        log.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")

        ver = wf.verify_workflow(self.ws, "t1", log_path=log)
        self.assertEqual(ver["verdict"], "PASS", ver)
        self.assertTrue(ver["process_compliance"]["event_log_cross_checked"])

        suite = json.loads((ROOT / "evals" / "workflows.json").read_text(encoding="utf-8"))
        spec = next(t for t in suite["tasks"] if t["id"] == "wf-edu-app-synthetic")
        proc = workflow_check.evaluate_process(spec, self.ws, log_path=log)
        self.assertTrue(proc["passed"], proc)

    def test_learning_os_incident_partial_activation_fails(self):
        """Reproduces the Learning OS failure: only 2 skills loaded, 0 refs, no design-system, no QA/review."""
        wf.init_workflow("web-product", "product", "Learning OS synthetic", self.ws, surface_mode="learn", task_id="inc")
        wf.main(["record-skill", "web-design-orchestrator", "--workspace", str(self.ws), "--task-id", "inc"])
        wf.main(["record-skill", "premium-dashboard-builder", "--workspace", str(self.ws), "--task-id", "inc"])
        self._write_file("index.html", "<html><body>hello</body></html>")
        wf.update_stage(self.ws, "inc", "scope-and-classify", "done")
        wf.update_stage(self.ws, "inc", "design-system", "skipped", reason="implemented inline")
        wf.update_stage(self.ws, "inc", "build-interface", "done", evidence=["index.html"])

        ver = wf.verify_workflow(self.ws, "inc")
        self.assertEqual(ver["verdict"], "FAIL")
        codes = {v["code"] for v in ver["violations"]}
        self.assertIn("SKIPPED_MANDATORY_STAGE", codes)
        self.assertIn("STAGE_OUT_OF_ORDER", codes)
        self.assertIn("MISSING_REFERENCE", codes)
        self.assertIn("MISSING_INDEPENDENT_REVIEW", codes)

    def test_out_of_order_build_before_design_system_fails(self):
        wf.init_workflow("web-product", "product", "Order test", self.ws, surface_mode="operate", task_id="ord")
        self._write_file("tokens.css", ":root { --a: 1; }")
        self._write_file("index.html", "<html></html>")
        wf.update_stage(self.ws, "ord", "scope-and-classify", "done")
        # Wrong order: build-interface completed before design-system
        wf.update_stage(self.ws, "ord", "build-interface", "done", evidence=["index.html"])
        wf.update_stage(self.ws, "ord", "design-system", "done", evidence=["tokens.css"])
        ver = wf.verify_workflow(self.ws, "ord")
        self.assertEqual(ver["verdict"], "FAIL")
        self.assertIn("STAGE_OUT_OF_ORDER", {v["code"] for v in ver["violations"]})

    def test_unverified_self_report_claim_caught_by_event_log(self):
        wf.init_workflow("web-product", "standard", "Fake claim test", self.ws, surface_mode="operate", task_id="fake")
        wf.main(["record-skill", "premium-dashboard-builder", "--workspace", str(self.ws), "--task-id", "fake"])
        wf.main(["record-ref", "premium-dashboard-builder/operational-craft.md", "--workspace", str(self.ws), "--task-id", "fake"])
        empty_log = self.ws / "empty.jsonl"
        empty_log.write_text('{"type":"tool_use","name":"Write","input":{"path":"index.html"}}\n', encoding="utf-8")
        ver = wf.verify_workflow(self.ws, "fake", log_path=empty_log)
        codes = {v["code"] for v in ver["violations"]}
        self.assertIn("UNVERIFIED_SKILL_CLAIM", codes)
        self.assertIn("UNVERIFIED_REFERENCE_CLAIM", codes)

    def test_missing_evidence_file_and_blocked_review_never_pass(self):
        wf.init_workflow("web-product", "product", "Blocked review", self.ws, surface_mode="operate", task_id="blk")
        for sk in ("web-design-orchestrator", "design-system-architect", "premium-dashboard-builder", "frontend-visual-qa"):
            wf.main(["record-skill", sk, "--workspace", str(self.ws), "--task-id", "blk"])
        for rf in ("design-system-architect/system-craft.md", "design-system-architect/interface-craft.md",
                   "premium-dashboard-builder/operational-craft.md", "frontend-visual-qa/aesthetic-critique.md"):
            wf.main(["record-ref", rf, "--workspace", str(self.ws), "--task-id", "blk"])
        self._write_file("tokens.css", ":root { --x: 1; }")
        self._write_file("index.html", "<html></html>")
        self._write_file("qa/report.md", "QA done.")
        wf.update_stage(self.ws, "blk", "scope-and-classify", "done")
        wf.update_stage(self.ws, "blk", "design-system", "done", evidence=["tokens.css"])
        wf.update_stage(self.ws, "blk", "build-interface", "done", evidence=["index.html"])
        wf.update_stage(self.ws, "blk", "rendered-visual-qa", "done", evidence=["qa/nonexistent.md"])
        ver_missing = wf.verify_workflow(self.ws, "blk")
        self.assertIn("MISSING_EVIDENCE_FILE", {v["code"] for v in ver_missing["violations"]})

        # Fix evidence, but independent review is BLOCKED -> workflow must be BLOCKED, never PASS
        wf.update_stage(self.ws, "blk", "rendered-visual-qa", "done", evidence=["qa/report.md"])
        # Remove nonexistent path cleanly for the blocked-review test
        p = self.ws / ".skills-workflow" / "blk.json"
        st = json.loads(p.read_text(encoding="utf-8"))
        for s in st["stages"]:
            if s["id"] == "rendered-visual-qa":
                s["evidence_paths"] = ["qa/report.md"]
        p.write_text(json.dumps(st), encoding="utf-8")
        wf.main(["record-review", "--agent", "visual-critic", "--status", "blocked",
                 "--reason", "subagent runtime unavailable", "--workspace", str(self.ws), "--task-id", "blk"])
        wf.update_stage(self.ws, "blk", "independent-review", "blocked", notes="subagent unavailable")
        wf.update_stage(self.ws, "blk", "refine-and-final-validate", "blocked", notes="waiting on independent review")
        ver_blk = wf.verify_workflow(self.ws, "blk")
        self.assertEqual(ver_blk["verdict"], "BLOCKED", ver_blk)

    def test_compaction_fixture_recovers_exact_pending_state(self):
        comp_ws = self.ws / "compacted"
        shutil.copytree(ROOT / "evals" / "fixtures" / "edu-app-compacted", comp_ws)
        active_md = (comp_ws / ".skills-workflow" / "ACTIVE.md").read_text(encoding="utf-8")
        self.assertIn("edu-compacted-01", active_md)
        self.assertIn("build-interface", active_md)
        self.assertIn("premium-dashboard-builder", active_md)
        # Before finishing remaining stages, verify MUST fail
        ver = wf.verify_workflow(comp_ws)
        self.assertEqual(ver["verdict"], "FAIL")
        self.assertEqual(ver["process_compliance"]["required_stages_done"], 2)
        # Pre-compaction skills/refs must not false-fail when cross-checking a post-compaction session log
        resumed_log = self.ws / "resumed.jsonl"
        resumed_log.write_text('{"type":"tool_use","name":"Skill","input":{"skill":"premium-dashboard-builder"}}\n', encoding="utf-8")
        wf.main(["record-skill", "premium-dashboard-builder", "--workspace", str(comp_ws)])
        ver_log = wf.verify_workflow(comp_ws, log_path=resumed_log)
        codes = {v["code"] for v in ver_log["violations"]}
        self.assertNotIn("UNVERIFIED_SKILL_CLAIM", codes)
        self.assertNotIn("UNVERIFIED_REFERENCE_CLAIM", codes)

    def test_micro_css_control_passes_minimal_and_fails_over_activation(self):
        suite = json.loads((ROOT / "evals" / "workflows.json").read_text(encoding="utf-8"))
        spec = next(t for t in suite["tasks"] if t["id"] == "wf-micro-css-control")
        micro_ws = self.ws / "micro"
        shutil.copytree(ROOT / "evals" / "fixtures" / "micro-css-fix", micro_ws)
        (micro_ws / "styles.css").write_text(".btn-save { padding-top: 8px; }\n", encoding="utf-8")

        clean_log = self.ws / "micro_clean.jsonl"
        clean_log.write_text('{"type":"tool_use","name":"Edit","input":{"path":"styles.css"}}\n', encoding="utf-8")
        proc_ok = workflow_check.evaluate_process(spec, micro_ws, log_path=clean_log)
        qual_ok = workflow_check.evaluate_output_quality("wf-micro-css-control", micro_ws)
        self.assertTrue(proc_ok["passed"], proc_ok)
        self.assertEqual(qual_ok["passed"], qual_ok["total"], qual_ok)

        bloated_log = self.ws / "micro_bloated.jsonl"
        bloated_log.write_text('{"type":"tool_use","name":"Skill","input":{"skill":"web-design-orchestrator"}}\n', encoding="utf-8")
        proc_bad = workflow_check.evaluate_process(spec, micro_ws, log_path=bloated_log)
        self.assertFalse(proc_bad["passed"])
        self.assertIn("OVER_ACTIVATION", {v["code"] for v in proc_bad["violations"]})


class DoctorRecommenderAndRubricTests(unittest.TestCase):
    def test_lint_references_has_zero_unlinked_and_mandatory_gates(self):
        rep = skills.lint_references()
        self.assertEqual(rep["unlinked"], [], rep["unlinked"])
        self.assertGreaterEqual(rep["counts"].get("mandatory-gated", 0), 10)

    def test_recommend_profile_is_read_only_and_detects_web_edu_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = pathlib.Path(tmp)
            (proj / "package.json").write_text('{"dependencies":{"next":"15","react":"19","tailwindcss":"4"}}', encoding="utf-8")
            (proj / "README.md").write_text("# Learning OS Web\nSpaced repetition and adaptive study tutor.\n", encoding="utf-8")
            before = sorted(p.name for p in proj.iterdir())
            rec = skills.recommend_profile(proj)
            after = sorted(p.name for p in proj.iterdir())
            self.assertEqual(before, after, "recommend-profile must never modify the target project")
            self.assertFalse(rec["applied"])
            self.assertIn("web", rec["recommended_profiles"])
            self.assertIn("education", rec["recommended_profiles"])

    def test_blind_packet_strips_workflow_metadata_and_unblinds_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            ra, rb, pack = root / "run_a", root / "run_b", root / "pack"
            for d, label in ((ra, "A-content"), (rb, "B-content")):
                (d / ".skills-workflow").mkdir(parents=True)
                (d / ".skills-workflow" / "ACTIVE.md").write_text("SECRET CONDITION", encoding="utf-8")
                (d / "index.html").write_text(f"<h1>{label}</h1>", encoding="utf-8")
                (d / "trace.jsonl").write_text("{}\n", encoding="utf-8")
            quality_rubric.build_blind_packet(ra, rb, pack, "edu-app", seed=7)
            for cid in ("candidate_1", "candidate_2"):
                self.assertFalse((pack / cid / ".skills-workflow").exists())
                self.assertFalse((pack / cid / "trace.jsonl").exists())
                self.assertTrue((pack / cid / "index.html").is_file())
            scores = pack / "scores.json"
            scores.write_text(json.dumps({"candidate_1": {"functional_fidelity": 5}, "candidate_2": {"functional_fidelity": 3}}), encoding="utf-8")
            unb = quality_rubric.unblind(pack, scores)
            self.assertEqual(set(unb["results"]), {"A", "B"})


if __name__ == "__main__":
    unittest.main()
