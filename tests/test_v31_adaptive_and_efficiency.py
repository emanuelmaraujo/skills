"""Regression tests for Skills Ecosystem V3.1 (Adaptive Discovery, Hooks, Efficiency, Learning Gates, Rubrics)."""
from __future__ import annotations

import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "evals"))

import skills  # noqa: E402
import workflows as wf  # noqa: E402
import learnings  # noqa: E402
import efficiency  # noqa: E402
import quality_rubric  # noqa: E402


class AdaptiveDiscoveryTests(unittest.TestCase):
    def test_compact_index_covers_all_skills_with_major_reduction(self):
        rep = skills.compact_index()
        lib = skills.library_skills(include_hash=False)
        self.assertEqual(rep["skills"], len(lib))
        self.assertGreater(rep["savings_pct"], 75.0)
        for name in lib:
            self.assertIn(name, rep["text"])

    def test_discover_routes_edu_pos_and_silences_micro_tasks(self):
        edu = skills.discover("Construa o aplicativo web educacional de revisão espaçada com design system e QA visual")
        self.assertEqual(edu["workflow"], "web-product")
        self.assertEqual(edu["surface_mode"], "learn")
        cand_names = [c["skill"] for c in edu["candidates"]]
        self.assertIn("web-design-orchestrator", cand_names)
        self.assertIn("design-system-architect", cand_names)
        self.assertIn("premium-dashboard-builder", cand_names)

        pos = skills.discover("Crie a tela de PDV mobile-first com comanda, pagamento PIX e cupom térmico")
        self.assertEqual(pos["workflow"], "web-product")
        self.assertEqual(pos["surface_mode"], "operate")
        self.assertTrue(any(cf["canonical_library_skill"] == "premium-dashboard-builder" for cf in pos["plugin_conflicts"]))

        micro = skills.discover("Troque o padding-top de 12px para 8px em styles.css")
        self.assertEqual(micro["tier"], "micro")
        self.assertEqual(micro["candidates"], [])

        # High-risk short prompt starting with "Renomeie" must NOT be silenced as micro!
        high_risk_short = skills.discover("Renomeie tenant_id na migração Postgres e atualize as policies RLS e webhook de reembolso")
        self.assertEqual(high_risk_short["workflow"], "backend-change")
        self.assertEqual(high_risk_short["tier"], "high-risk")
        self.assertTrue(len(high_risk_short["candidates"]) > 0)

    def test_focus_suppress_plugin_overlaps_restores_cleanly_on_clear(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = pathlib.Path(tmp)
            settings = proj / ".claude" / "settings.local.json"
            settings.parent.mkdir()
            before = {"skillOverrides": {"custom-plugin": "on"}}
            settings.write_text(json.dumps(before), encoding="utf-8")
            skills.focus(["web"], proj, clear=False, dry=False, suppress_plugin_overlaps=True)
            after = json.loads(settings.read_text(encoding="utf-8"))["skillOverrides"]
            self.assertEqual(after["custom-plugin"], "on")
            self.assertEqual(after.get("web-perf"), "name-only")
            self.assertEqual(after.get("a11y-debugging"), "name-only")
            skills.focus([], proj, clear=True, dry=False)
            self.assertEqual(json.loads(settings.read_text(encoding="utf-8")), before)


class AdaptiveHookProtocolTests(unittest.TestCase):
    def _run_hook(self, platform: str, event: str, payload: dict, cwd: pathlib.Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "adaptive_hook.py"),
             "--platform", platform, "--event", event, "--cwd", str(cwd)],
            input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8", timeout=30,
        )

    def test_antigravity_pre_invocation_debounces_and_silences_micro(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = pathlib.Path(tmp)
            # Invocation 0 with complex prompt -> injects discovery shortlist in strict protojson
            r0 = self._run_hook("antigravity", "pre-invocation",
                                {"invocationNum": 0, "lastUserInput": "Construa um app educacional com design system"}, ws)
            self.assertEqual(r0.returncode, 0)
            out0 = json.loads(r0.stdout)
            self.assertIn("injectSteps", out0)
            self.assertIn("premium-dashboard-builder", out0["injectSteps"][0]["systemMessage"]["systemMessage"])
            # Invocation > 0 -> debounced to empty {}
            r1 = self._run_hook("antigravity", "pre-invocation",
                                {"invocationNum": 1, "lastUserInput": "Construa um app educacional com design system"}, ws)
            self.assertEqual(json.loads(r1.stdout), {})
            # Micro task -> empty {}
            rm = self._run_hook("antigravity", "pre-invocation",
                                {"invocationNum": 0, "lastUserInput": "Troque o padding-top de 12px para 8px"}, ws)
            self.assertEqual(json.loads(rm.stdout), {})

    def test_stop_gate_enforces_workflow_and_respects_anti_loop(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = pathlib.Path(tmp)
            wf.init_workflow("web-product", "product", "Test gate", ws, surface_mode="learn", task_id="g1")
            # Antigravity Stop -> continue on incomplete workflow
            ra = self._run_hook("antigravity", "stop", {"continuationActive": False}, ws)
            self.assertEqual(json.loads(ra.stdout)["decision"], "continue")
            # Antigravity Stop with continuationActive=True -> anti-loop allow
            ra2 = self._run_hook("antigravity", "stop", {"continuationActive": True}, ws)
            self.assertEqual(json.loads(ra2.stdout)["decision"], "allow")
            # Codex Stop -> exit 2 + block JSON
            rcx = self._run_hook("codex", "stop", {"stop_hook_active": False}, ws)
            self.assertEqual(rcx.returncode, 2)
            self.assertEqual(json.loads(rcx.stdout)["decision"], "block")
            # Claude Stop -> exit 2 + stderr reason
            rcl = self._run_hook("claude", "stop", {"stop_hook_active": False}, ws)
            self.assertEqual(rcl.returncode, 2)
            self.assertIn("failed completion gate", rcl.stderr)
            # Claude Stop with stop_hook_active=True -> allow (anti-loop)
            rcl2 = self._run_hook("claude", "stop", {"stop_hook_active": True}, ws)
            self.assertEqual(rcl2.returncode, 0)
            # Corrupt active workflow state must NOT silently pass Stop AND must log a diagnostic line
            (ws / ".skills-workflow" / "g1.json").write_text("{corrupt", encoding="utf-8")
            rc_bad = self._run_hook("claude", "stop", {"stop_hook_active": False}, ws)
            self.assertEqual(rc_bad.returncode, 2)
            self.assertIn("could not be verified", rc_bad.stderr)
            err_log = ws / ".skills-workflow" / "hook-errors.jsonl"
            self.assertTrue(err_log.is_file())
            self.assertIn("JSONDecodeError", err_log.read_text(encoding="utf-8"))

    def test_hook_fails_open_on_non_dict_json_or_bad_cwd_and_templates_parse_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = pathlib.Path(tmp)
            for bad_in in ("[]", '"hello"', "null", '{"cwd": 123}'):
                r = subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / "adaptive_hook.py"),
                     "--platform", "antigravity", "--event", "pre-invocation"],
                    input=bad_in, capture_output=True, text=True, encoding="utf-8", cwd=ws, timeout=30,
                )
                self.assertEqual(r.returncode, 0, bad_in)
                self.assertEqual(json.loads(r.stdout), {}, bad_in)
        for plat in ("claude", "codex", "antigravity"):
            parsed = json.loads(wf.hook_template(plat))
            self.assertNotIn("_comment", parsed, plat)
        self.assertIn("hooks", json.loads(wf.hook_template("codex")))
        # save_state must reject path traversal task_ids
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                wf.save_state(pathlib.Path(tmp), {"task_id": "../../escape", "workflow_id": "web-product",
                                                  "tier": "micro", "goal": "x", "stages": {}})


class EfficiencyAndContinuousLearningTests(unittest.TestCase):
    def test_efficiency_compare_separates_axes_and_guards_n1(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp)
            (d / "b.jsonl").write_text(
                '{"type":"tool_use","name":"Write","input":{"file_path":"a.py"}}\n'
                '{"type":"tool_use","name":"Edit","input":{"file_path":"a.py"}}\n'
                '{"type":"tool_use","name":"Edit","input":{"file_path":"a.py"}}\n', encoding="utf-8")
            (d / "c.jsonl").write_text(
                '{"type":"tool_use","name":"Write","input":{"file_path":"a.py"}}\n', encoding="utf-8")
            base = {"label": "without", "results": [{"runner": "claude", "id": "t1", "status": "observed",
                    "activated": [], "references_read": [], "delegated": [], "seconds": 60.0, "tokens": 100000,
                    "cost_usd": 0.50, "check": {"passed": 3, "total": 5}, "log": "b.jsonl"}]}
            cand = {"label": "with", "results": [{"runner": "claude", "id": "t1", "status": "observed",
                    "activated": ["backend-service-engineering"], "references_read": ["backend-service-engineering/migration-and-concurrency.md"],
                    "delegated": ["independent-reviewer"], "seconds": 80.0, "tokens": 130000,
                    "cost_usd": 0.70, "check": {"passed": 5, "total": 5}, "log": "c.jsonl"}]}
            (d / "base.json").write_text(json.dumps(base), encoding="utf-8")
            (d / "cand.json").write_text(json.dumps(cand), encoding="utf-8")
            rep = efficiency.compare_runs(d / "base.json", d / "cand.json")
            row = rep["comparisons"][0]
            self.assertEqual(row["verdict"], "OBSERVATION_GAIN")  # n=1 never claims MEASURED_GAIN
            self.assertEqual(row["baseline"]["efficiency"]["mean_rework_edits"], 2.0)
            self.assertEqual(row["candidate"]["efficiency"]["mean_rework_edits"], 0.0)
            self.assertAlmostEqual(row["deltas"]["quality_delta"], 0.4)
            self.assertAlmostEqual(row["deltas"]["incremental_cost_usd"], 0.2)

            # Skipped-budget + second condition must NEVER inflate n_scored to 2 or emit MEASURED_GAIN
            base_mix = {"label": "b", "results": [
                {"runner": "claude", "id": "t1", "condition": "base", "status": "observed", "activated": [],
                 "references_read": [], "delegated": [], "seconds": 50.0, "tokens": 1000, "cost_usd": 0.2,
                 "check": {"passed": 2, "total": 5}},
                {"runner": "claude", "id": "t1", "condition": "base", "status": "skipped-budget", "activated": [],
                 "references_read": [], "delegated": [], "seconds": 0, "tokens": 0, "cost_usd": 0.0,
                 "check": {"passed": 0, "total": None}},
                {"runner": "claude", "id": "t1", "condition": "agents", "status": "observed", "activated": [],
                 "references_read": [], "delegated": [], "seconds": 60.0, "tokens": 1200, "cost_usd": 0.3,
                 "check": {"passed": 3, "total": 5}},
            ]}
            cand_mix = {"label": "c", "results": [
                {"runner": "claude", "id": "t1", "condition": "base", "status": "observed", "activated": [],
                 "references_read": [], "delegated": [], "seconds": 55.0, "tokens": 1100, "cost_usd": 0.25,
                 "check": {"passed": 5, "total": 5}},
                {"runner": "claude", "id": "t1", "condition": "base", "status": "skipped-budget", "activated": [],
                 "references_read": [], "delegated": [], "seconds": 0, "tokens": 0, "cost_usd": 0.0,
                 "check": {"passed": 0, "total": None}},
            ]}
            (d / "bm.json").write_text(json.dumps(base_mix), encoding="utf-8")
            (d / "cm.json").write_text(json.dumps(cand_mix), encoding="utf-8")
            rep_mix = efficiency.compare_runs(d / "bm.json", d / "cm.json")
            base_row = next(r for r in rep_mix["comparisons"] if r["condition"] == "base")
            self.assertEqual(base_row["baseline"]["n_scored"], 1)
            self.assertEqual(base_row["verdict"], "OBSERVATION_GAIN")

            # Path normalization + Codex item.completed non-double-count
            (d / "codex.jsonl").write_text(
                '{"type":"item.completed","item":{"type":"file_change","changes":[{"path":"src\\\\a.py"},{"path":"./src/a.py"}]}}\n'
                '{"type":"item.completed","item":{"type":"mcp_tool_call","tool_name":"x"}}\n', encoding="utf-8")
            le = efficiency.parse_log_efficiency(d / "codex.jsonl")
            self.assertEqual(le["tool_calls"], 2)
            self.assertEqual(le["rework_edits"], 1)

    def test_learnings_promotion_gate_blocks_unreviewed_and_allows_full_5_stage(self):
        proposed = {
            "id": "lrn-2026-12-20-test", "title": "t", "status": "proposed", "kind": "pitfall",
            "scope": {"skills": ["web-design-orchestrator"], "projects": ["learning-os-web"]},
            "claim": "Short claim.", "provenance": {"source_type": "incident", "ref": "inc-1"},
            "evidence": [{"n": 1}], "validation": {"method": "m", "result": None},
            "limitations": "n=1", "review_by": "2027-03-01",
        }
        g1 = learnings.promotion_gate(proposed)
        self.assertFalse(g1["ready_for_promotion"])
        self.assertIn("3_validation", g1["missing_gates"])
        self.assertIn("4_independent_review", g1["missing_gates"])
        self.assertIn("5_human_approval", g1["missing_gates"])

        # Validated entry with promoted_to MUST NOT bypass stages 4 and 5!
        bypass_attempt = dict(proposed, status="validated",
                              validation={"kind": "automated-test", "method": "m", "result": "pass"},
                              promoted_to="some-pr")
        gb = learnings.promotion_gate(bypass_attempt)
        self.assertFalse(gb["ready_for_promotion"])
        self.assertIn("4_independent_review", gb["missing_gates"])
        self.assertIn("5_human_approval", gb["missing_gates"])

        # Proposed with ['all', 'tilinto'] must be rejected by problems()
        self.assertTrue(learnings.problems([dict(proposed, _line=1, scope={"skills": ["web-design-orchestrator"], "projects": ["all", "tilinto"]})]))

        # Whitespace-only review_evidence / approved_by must NOT satisfy stages 4 and 5
        ws_bypass = dict(proposed, status="validated",
                         validation={"kind": "automated-test", "method": "m", "result": "pass"},
                         review_evidence="   ", approved_by="\t\n")
        gws = learnings.promotion_gate(ws_bypass)
        self.assertFalse(gws["ready_for_promotion"])
        self.assertIn("4_independent_review", gws["missing_gates"])
        self.assertIn("5_human_approval", gws["missing_gates"])

        ready = dict(proposed, status="validated",
                     validation={"kind": "automated-test", "method": "m", "result": "pass 2/2"},
                     review_evidence="independent-reviewer APPROVE", approved_by="operator")
        g2 = learnings.promotion_gate(ready)
        self.assertTrue(g2["ready_for_promotion"], g2)

    def test_quality_rubric_covers_all_7_frontend_surfaces_and_guards_n1(self):
        for surface in ("saas", "edu-app", "productivity", "mobile-pos", "dashboard", "landing", "portfolio", "backend"):
            self.assertIn(surface, quality_rubric.RUBRICS)
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            ra, rb, pack = root / "a", root / "b", root / "pack"
            ra.mkdir(); rb.mkdir()
            (ra / "index.html").write_text("<h1>A</h1>", encoding="utf-8")
            (rb / "index.html").write_text("<h1>B</h1>", encoding="utf-8")
            quality_rubric.build_blind_packet(ra, rb, pack, "mobile-pos", seed=9)
            scores = pack / "scores.json"
            scores.write_text(json.dumps({"candidate_1": {"thumb_ergonomics": 5}, "candidate_2": {"thumb_ergonomics": 3}}), encoding="utf-8")
            res1 = quality_rubric.unblind(pack, scores, trials=1)
            self.assertIn("OBSERVATION_ONLY", res1["inference_guard"])
            res2 = quality_rubric.unblind(pack, scores, trials=2)
            self.assertIn("PAIRED_MULTI_TRIAL", res2["inference_guard"])
            res0 = quality_rubric.unblind(pack, scores, trials=0)
            self.assertIn("INVALID_TRIALS", res0["inference_guard"])
            # Unknown dimensions, bools, and out-of-range scores must be ignored and reported
            bad_scores = pack / "bad_scores.json"
            bad_scores.write_text(json.dumps({
                "candidate_1": {"thumb_ergonomics": 5, "bogus_dim": 5, "operational_clarity": True, "print_and_contract_fidelity": 9},
                "candidate_2": {"thumb_ergonomics": 4},
            }), encoding="utf-8")
            res_bad = quality_rubric.unblind(pack, bad_scores, trials=1)
            cand1_rec = next(v for v in res_bad["results"].values() if v["blind_id"] == "candidate_1")
            self.assertIn("bogus_dim", cand1_rec["unknown_dimensions_ignored"])
            self.assertTrue(len(cand1_rec["invalid_scores_ignored"]) >= 2)
            self.assertTrue(cand1_rec["missing_dimensions"])


if __name__ == "__main__":
    unittest.main()
