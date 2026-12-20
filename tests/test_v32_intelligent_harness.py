"""Targeted regression tests for Skills Ecosystem V3.2 (Intelligent Harness & Cross-AI Optimization)."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import skills  # noqa: E402
import adaptive_hook  # noqa: E402
import workflows as wf  # noqa: E402


def _git_init_commit(ws: pathlib.Path, fname: str = "app.py", content: str = "x = 1\n", msg: str = "init") -> str:
    if not (ws / ".git").exists():
        subprocess.run(["git", "init", "-q"], cwd=ws, check=True)
        subprocess.run(["git", "config", "user.email", "t@local.test"], cwd=ws, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=ws, check=True)
    (ws / fname).write_text(content, encoding="utf-8")
    subprocess.run(["git", "add", fname], cwd=ws, check=True)
    subprocess.run(["git", "commit", "-q", "-m", msg], cwd=ws, check=True)
    return wf.git_rev(ws) or ""


class DynamicRoutingAndContextTests(unittest.TestCase):
    def test_impact_based_complexity_decoupled_from_prompt_length(self):
        # Verbose (>200 chars) localized CSS padding tweak must stay micro with 0 skills
        long_micro = (
            "Oi, na tela de configuracoes eu notei que o botao salvar esta um pouquinho desalinhado "
            "verticalmente em relacao ao campo ao lado, entao gostaria que voce ajustasse apenas o padding-top "
            "da classe .btn-save de 12px para 8px sem mexer em mais nada do layout nem em outros arquivos."
        )
        self.assertGreater(len(long_micro), 200)
        rep_micro = skills.discover(long_micro)
        self.assertEqual(rep_micro["tier"], "micro")
        self.assertEqual(rep_micro["candidates"], [])

        # Short 5-word high-impact prompt must escalate to high-risk
        short_risk = "Migre a tabela de pagamentos"
        rep_risk = skills.discover(short_risk)
        self.assertEqual(rep_risk["tier"], "high-risk")
        self.assertTrue(rep_risk["high_impact"])
        self.assertTrue(any(c["skill"] == "backend-service-engineering" for c in rep_risk["candidates"]))

    def test_dynamic_sizing_and_multidisciplinary_composition(self):
        # Focused single-domain standard task -> compact shortlist (1-2 skills, not fixed 4)
        focused = skills.discover("Ajuste a escala tipografica e os tokens de design do sistema")
        self.assertGreaterEqual(len(focused["candidates"]), 1)
        self.assertLessEqual(len(focused["candidates"]), 2)
        self.assertEqual(focused["candidates"][0]["skill"], "design-system-architect")

        # Multidisciplinary SaaS + Backend + BI -> collects primary + secondary domains + composed stages
        multi = skills.discover(
            "Construa um SaaS multi-tenant com dashboard operacional, webhooks idempotentes no backend e analise de KPIs em BI"
        )
        self.assertTrue(len(multi["secondary_domains"]) >= 2, multi)
        self.assertTrue(len(multi["composed_stages"]) >= 2, multi)
        self.assertGreaterEqual(len(multi["candidates"]), 3)
        self.assertLessEqual(len(multi["candidates"]), 5)

    def test_platform_neutral_context_precedence_and_stage_dedup_in_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = pathlib.Path(tmp)
            # Pre-existing Claude focus says 'education', neutral .ai/skills-context.json overrides with 'web' + guardrails
            (ws / ".claude").mkdir()
            (ws / ".claude" / "skills-focus.json").write_text(json.dumps({"profiles": ["education"]}), encoding="utf-8")
            skills.write_project_context(
                ws, profiles=["web", "engineering"], purpose="PDV Mobile multi-tenant",
                workflows=["web-product", "backend-change"],
                constraints=["Zero runtime errors", "Preserve tenant isolation"],
                suppress_overlaps=True,
            )
            ctx = skills.load_project_context(ws)
            self.assertEqual(ctx["source"], ".ai/skills-context.json")
            self.assertEqual(ctx["profiles"], ["engineering", "web"])
            # CLI context --init --sync-claude must succeed cleanly (no dry_run TypeError)
            rc = skills.main(["context", "--init", "--project", str(ws), "--profile", "web", "--sync-claude"])
            self.assertEqual(rc, 0)
            self.assertTrue((ws / ".claude" / "settings.local.json").is_file())
            # Every recommended_reference returned for security-audit must exist on disk
            sec_rep = skills.discover("Faca uma auditoria de seguranca OWASP nesta API")
            for ref in sec_rep["recommended_references"]:
                sk, fname = ref.split("/", 1)
                self.assertTrue((ROOT / "skills" / sk / "references" / fname).is_file(), ref)

            # Active workflow with scope-and-classify done & web-design-orchestrator already loaded
            wf.init_workflow("web-product", "product", "App educacional", ws, surface_mode="learn", task_id="t1")
            wf.main(["record-skill", "web-design-orchestrator", "--workspace", str(ws), "--task-id", "t1"])
            wf.main(["stage", "scope-and-classify", "--status", "done", "--workspace", str(ws), "--task-id", "t1"])

            rep = skills.discover("Continue implementando o app educacional com design system", project=ws)
            self.assertEqual(rep["active_stage"], "design-system")
            self.assertIn("web-design-orchestrator", rep["skipped_already_loaded"])
            self.assertNotIn("web-design-orchestrator", [c["skill"] for c in rep["candidates"]])
            self.assertEqual(rep["candidates"][0]["skill"], "design-system-architect")
            self.assertLessEqual(len(rep["recommended_references"]), 2)

            # Hook respects char budget and includes neutral project guardrails
            r = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "adaptive_hook.py"), "--platform", "codex", "--event", "user-prompt"],
                input=json.dumps({"cwd": str(ws), "prompt": "Continue implementando o app educacional com design system"}),
                capture_output=True, text=True, encoding="utf-8", timeout=20,
            )
            self.assertEqual(r.returncode, 0)
            self.assertIn("design-system-architect", r.stdout)
            self.assertNotIn("- `web-design-orchestrator`", r.stdout)
            self.assertIn("Zero runtime errors", r.stdout)
            self.assertLessEqual(len(r.stdout), 1150)

            # Tight char budget must NEVER silently drop mandatory Essential refs or Project guardrails
            tight = adaptive_hook.format_discovery_note(
                "Construa um SaaS com dashboard, webhooks idempotentes no backend e analise de KPIs em BI",
                ws, max_chars=480,
            )
            self.assertIn("Essential refs", tight)
            self.assertIn("Zero runtime errors", tight)
            self.assertIn("design-system-architect", tight)


class MultiTaskRevisionAndHandoffTests(unittest.TestCase):
    def test_multitask_dependencies_ready_and_switch(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = pathlib.Path(tmp)
            _git_init_commit(ws)
            wf.init_workflow("backend-change", "micro", "API base", ws, task_id="t-api")
            wf.init_workflow("web-product", "micro", "UI screen", ws, task_id="t-ui", depends_on_tasks=["t-api"])
            rows = {r["task_id"]: r for r in wf.list_tasks(ws)}
            self.assertEqual(rows["t-api"]["readiness"], "READY")
            self.assertEqual(rows["t-ui"]["readiness"], "WAITING")
            self.assertEqual(rows["t-ui"]["unmet_dependencies"], ["t-api"])

            # Verify t-ui fails with UPSTREAM_TASK_INCOMPLETE while t-api is unfinished
            for st in ("scope-and-classify", "implement-or-fix", "verify-change"):
                wf.update_stage(ws, "t-ui", st, "done")
            wf.main(["record-skill", "web-design-orchestrator", "--workspace", str(ws), "--task-id", "t-ui"])
            ver_wait = wf.verify_workflow(ws, "t-ui")
            self.assertEqual(ver_wait["verdict"], "FAIL")
            self.assertIn("UPSTREAM_TASK_INCOMPLETE", {v["code"] for v in ver_wait["violations"]})

            # Switch to t-api and complete it -> t-ui becomes READY/PASS
            wf.switch_task(ws, "t-api")
            self.assertIn("Active Workflow: t-api", (ws / ".skills-workflow" / "ACTIVE.md").read_text(encoding="utf-8"))
            wf.main(["record-skill", "engineering-tdd-implementer", "--workspace", str(ws), "--task-id", "t-api"])
            wf.main(["record-ref", "engineering-tdd-implementer/evidence-patterns.md", "--workspace", str(ws), "--task-id", "t-api"])
            (ws / "tests.log").write_text("OK\n", encoding="utf-8")
            wf.update_stage(ws, "t-api", "scope-and-risk", "done")
            wf.update_stage(ws, "t-api", "implement-with-tests", "done", evidence=["tests.log"])
            self.assertEqual(wf.verify_workflow(ws, "t-ui")["verdict"], "PASS")
            # Adding an open blocker to upstream t-api must re-fail downstream t-ui!
            wf.main(["add-blocker", "--id", "b1", "--description", "wait db", "--workspace", str(ws), "--task-id", "t-api"])
            self.assertEqual(wf.verify_workflow(ws, "t-ui")["verdict"], "FAIL")

    def test_revision_bound_stale_review_and_cycle_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = pathlib.Path(tmp)
            rev1 = _git_init_commit(ws, "orders.py", "def refund(): return 1\n", "v1")
            wf.init_workflow("backend-change", "high-risk", "Refund", ws, task_id="r1", max_review_cycles=2)
            for sk in ("engineering-tdd-implementer", "backend-service-engineering", "secure-coding-baseline", "engineering-independent-review"):
                wf.main(["record-skill", sk, "--workspace", str(ws), "--task-id", "r1"])
            for rf in ("backend-service-engineering/migration-and-concurrency.md", "engineering-tdd-implementer/evidence-patterns.md"):
                wf.main(["record-ref", rf, "--workspace", str(ws), "--task-id", "r1"])
            (ws / "tests.log").write_text("OK\n", encoding="utf-8")
            (ws / "review.json").write_text('{"verdict":"APPROVE"}\n', encoding="utf-8")
            for st in ("scope-and-risk", "contract-and-invariants", "implement-with-tests", "security-baseline-check", "independent-code-review"):
                wf.update_stage(ws, "r1", st, "done", evidence=["tests.log", "review.json"])
            # 3 review cycles exceed cap of 2
            wf.main(["record-review", "--agent", "independent-reviewer", "--status", "done", "--verdict", "BLOCK", "--evidence", "review.json", "--workspace", str(ws), "--task-id", "r1"])
            wf.main(["record-review", "--agent", "independent-reviewer", "--status", "done", "--verdict", "BLOCK", "--evidence", "review.json", "--workspace", str(ws), "--task-id", "r1"])
            wf.main(["record-review", "--agent", "independent-reviewer", "--status", "done", "--verdict", "APPROVE", "--evidence", "review.json", "--workspace", str(ws), "--task-id", "r1"])
            ver1 = wf.verify_workflow(ws, "r1")
            self.assertEqual(ver1["verdict"], "PASS", ver1)
            self.assertIn("REVIEW_CYCLE_LIMIT_REACHED", {w["code"] for w in ver1["warnings"]})

            # Writing workflow/QA metadata does NOT falsely trigger STALE_REVIEW
            (ws / "qa").mkdir(exist_ok=True)
            (ws / "qa" / "notes.md").write_text("reviewed\n", encoding="utf-8")
            self.assertEqual(wf.verify_workflow(ws, "r1")["verdict"], "PASS")

            # Uncommitted edit to tracked code MUST invalidate approval (STALE_REVIEW)
            (ws / "orders.py").write_text("def refund(): return 999  # sneaky uncommitted edit\n", encoding="utf-8")
            ver_dirty = wf.verify_workflow(ws, "r1")
            self.assertEqual(ver_dirty["verdict"], "FAIL")
            self.assertIn("STALE_REVIEW", {v["code"] for v in ver_dirty["violations"]})

            # Restore tracked file -> PASS again; then new untracked code file MUST trigger STALE_REVIEW
            (ws / "orders.py").write_text("def refund(): return 1\n", encoding="utf-8")
            self.assertEqual(wf.verify_workflow(ws, "r1")["verdict"], "PASS")
            (ws / "untracked_patch.py").write_text("backdoor = True\n", encoding="utf-8")
            ver_untracked = wf.verify_workflow(ws, "r1")
            self.assertEqual(ver_untracked["verdict"], "FAIL")
            self.assertIn("STALE_REVIEW", {v["code"] for v in ver_untracked["violations"]})
            (ws / "untracked_patch.py").unlink()

            # New commit after approval -> STALE_REVIEW violation!
            rev2 = _git_init_commit(ws, "orders.py", "def refund(): return 2\n", "v2")
            self.assertNotEqual(rev1, rev2)
            ver2 = wf.verify_workflow(ws, "r1")
            self.assertEqual(ver2["verdict"], "FAIL")
            self.assertIn("STALE_REVIEW", {v["code"] for v in ver2["violations"]})

    def test_diff_scoped_review_packet_and_compact_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = pathlib.Path(tmp)
            base_rev = _git_init_commit(ws, "orders.py", "def refund(): return 1\n", "base")
            skills.write_project_context(ws, profiles=["engineering"], purpose="Billing service", constraints=["Idempotent webhooks"])
            wf.init_workflow("backend-change", "high-risk", "Partial refund", ws, task_id="h1")
            wf.main(["record-decision", "--decision", "Use Store lock + event_id set", "--owner", "backend-service-engineering", "--verified-by", "spec", "--workspace", str(ws), "--task-id", "h1"])
            (ws / "orders.py").write_text("def refund(amount):\n    return max(0, amount)\n", encoding="utf-8")
            (ws / "new_helper.py").write_text("def ok(): return True\n", encoding="utf-8")

            pkt = wf.build_review_packet(ws, "h1", base_ref=base_rev, max_chars=4000)
            self.assertIn("Stage 1 — Spec & Invariant Compliance", pkt["packet"])
            self.assertIn("Use Store lock", pkt["packet"])
            self.assertIn("+def refund(amount):", pkt["packet"])
            self.assertIn("?? new_helper.py", pkt["packet"])
            self.assertFalse(pkt["truncated"])
            # Reject leading '-' git option injection in base_ref
            with self.assertRaises(SystemExit):
                wf.build_review_packet(ws, "h1", base_ref="--output=pwned.txt")

            ho = wf.build_handoff(ws, "h1", target="codex", reason="quota")
            self.assertLess(ho["approx_tokens"], 600)
            self.assertIn("/codex:review", ho["brief"])
            self.assertIn("Idempotent webhooks", ho["brief"])
            st = json.loads((ws / ".skills-workflow" / "h1.json").read_text(encoding="utf-8"))
            self.assertEqual(st["checkpoints"][-1]["platform"], "handoff->codex")


if __name__ == "__main__":
    unittest.main()
