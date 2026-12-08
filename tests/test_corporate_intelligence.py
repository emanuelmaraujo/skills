"""Deterministic offline tests for corporate intelligence skills, profiles, agents and upstreams."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agents  # noqa: E402
import skills  # noqa: E402

NEW_CORPORATE_SKILLS = {
    "strategic-it-management",
    "it-service-management",
    "vendor-contract-management",
    "enterprise-automation-design",
    "organizational-change-management",
    "team-leadership-management",
    "executive-communication",
    "negotiation-decision-support",
    "business-intelligence-analysis",
    "corporate-document-production",
    "spreadsheet-analysis-engineering",
    "executive-presentation-design",
    "professional-productivity-management",
}

NEW_CORPORATE_AGENTS = {
    "strategic-advisor",
    "chief-of-staff",
    "business-analyst",
    "leadership-coach",
}


class CorporateSkillsAndProfilesTests(unittest.TestCase):
    def test_new_skills_have_no_lint_flags_or_new_confusable_pairs(self):
        rep = skills.lint_activation()
        for name in sorted(NEW_CORPORATE_SKILLS):
            self.assertIn(name, rep["skills"], f"missing skill {name}")
            self.assertEqual(rep["skills"][name]["flags"], [], f"{name}: {rep['skills'][name]['flags']}")
        for pair in rep["pairs"]:
            self.assertNotIn(pair["a"], NEW_CORPORATE_SKILLS, f"unexpected overlap: {pair}")
            self.assertNotIn(pair["b"], NEW_CORPORATE_SKILLS, f"unexpected overlap: {pair}")

    def test_corporate_profiles_install_cleanly_in_isolated_home(self):
        lib = skills.load_library()
        groups = {g["id"]: set(g["skills"]) for g in lib["groups"]}
        for profile in ("executive", "it-leadership", "productivity"):
            self.assertIn(profile, lib["profiles"])
            expected = sorted({s for gid in lib["profiles"][profile]["groups"] for s in groups[gid]})
            with tempfile.TemporaryDirectory() as tmp:
                home = pathlib.Path(tmp)
                try:
                    out = io.StringIO()
                    with contextlib.redirect_stdout(out):
                        rc = skills.main(["--home", str(home), "install", "--profile", profile])
                    self.assertEqual(rc, 0, out.getvalue())
                    rep_out = io.StringIO()
                    with contextlib.redirect_stdout(rep_out):
                        skills.main(["--home", str(home), "doctor", "--json"])
                    rep = json.loads(rep_out.getvalue())
                    for agent_name in ("claude", "codex", "gemini", "antigravity"):
                        self.assertEqual(rep["agents"][agent_name]["installed"], expected, (profile, agent_name))
                        self.assertEqual(rep["agents"][agent_name]["problems"], [], (profile, agent_name))
                finally:
                    for rel in (".claude/skills", ".agents/skills"):
                        folder = home / rel
                        if folder.is_dir():
                            for entry in folder.iterdir():
                                if skills.is_link(entry):
                                    skills.remove_link(entry)

    def test_lexical_router_ranks_each_new_corporate_skill_first(self):
        prompts = {
            "strategic-it-management": "Estruture o planejamento estratégico de TI, governança COBIT, portfólio Run/Grow/Transform e roadmap",
            "it-service-management": "Reorganize o service desk ITSM com matriz P1-P4, catálogo de serviços, CAB e CMDB/ITAM",
            "vendor-contract-management": "Compare propostas de telefonia em RFP pelo TCO, lock-in, SLAs contratuais e renovação",
            "enterprise-automation-design": "Priorize automações entre Power Automate, Dataverse, n8n, RPA e OCR com tratamento de exceções e HITL",
            "organizational-change-management": "Monte o plano de gestão de mudança organizacional com ADKAR, Kotter e sustentação 30-60-90 dias",
            "team-leadership-management": "Prepare feedback SBI, delegação situacional, 1:1 e PDI para equipe com maturidades diferentes",
            "executive-communication": "Redija comunicado executivo em BLUF e SCQA para a diretoria com escrita natural sem clichês de IA",
            "negotiation-decision-support": "Prepare negociação com BATNA, ZOPA e concessões e faça red team steelman da decisão",
            "business-intelligence-analysis": "Investigue queda de KPIs com mix-shift e estatística aplicada e revise o esquema estrela em Power BI e DAX",
            "corporate-document-production": "Produza relatório gerencial e parecer técnico em Word docx e PDF formatado com revisão visual",
            "spreadsheet-analysis-engineering": "Audite esta planilha Excel xlsx de orçamento e conciliação com Power Query e fórmulas com recálculo",
            "executive-presentation-design": "Crie apresentação executiva em PowerPoint pptx com títulos de ação e gráficos nativos editáveis",
            "professional-productivity-management": "Organize rotina semanal, preparação de reuniões, compromissos e consolidação de múltiplas notas",
        }
        for expected, prompt in prompts.items():
            top = skills.route(prompt, 3)
            self.assertTrue(top, expected)
            self.assertEqual(top[0]["skill"], expected, f"got {top} for {expected}")


class CorporateAgentsTests(unittest.TestCase):
    def test_new_agents_are_read_only_and_build_for_all_platforms(self):
        loaded = {m["name"]: (m, b) for m, b in agents.load_all()}
        for name in sorted(NEW_CORPORATE_AGENTS):
            self.assertIn(name, loaded)
            meta, _ = loaded[name]
            self.assertEqual(meta["role"], "investigate", name)
            self.assertNotIn("edit", meta["capabilities"], name)
            self.assertNotIn("shell", meta["capabilities"], name)
            self.assertIn("read", meta["capabilities"], name)

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "agents"
            written = agents.build(out_dir, only=sorted(NEW_CORPORATE_AGENTS))
            self.assertEqual(len(written), len(NEW_CORPORATE_AGENTS) * 3)
            for name in sorted(NEW_CORPORATE_AGENTS):
                codex_data = tomllib.loads((out_dir / "codex" / f"{name}.toml").read_text(encoding="utf-8"))
                self.assertEqual(codex_data["name"], name)
                agy_text = (out_dir / "antigravity" / f"{name}.md").read_text(encoding="utf-8")
                self.assertIn("commandExecutionPolicy: off", agy_text)
                claude_text = (out_dir / "claude" / f"{name}.md").read_text(encoding="utf-8")
                self.assertIn("disallowedTools:", claude_text)
                self.assertIn("Edit", claude_text)


class UpstreamsPolicyTests(unittest.TestCase):
    def test_upstreams_enforce_no_auto_import_and_unique_repos(self):
        data = json.loads((ROOT / "upstreams.json").read_text(encoding="utf-8"))
        sources = data["sources"]
        seen = set()
        for src in sources:
            repo = src["repository"].lower()
            self.assertNotIn(repo, seen, f"duplicate upstream: {src['repository']}")
            seen.add(repo)
            self.assertIs(src.get("automatic_import"), False, f"automatic_import must be false: {src['repository']}")


if __name__ == "__main__":
    unittest.main()
