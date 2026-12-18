"""Deterministic offline tests for learning science, exam prep, instructional design and academic research skills."""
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

NEW_LEARNING_SKILLS = {
    "adaptive-learning-tutor",
    "exam-preparation",
    "instructional-design",
    "academic-evidence-research",
}

ENHANCED_SKILLS = {
    "professional-productivity-management",
    "agent-skill-quality-engineer",
    "negotiation-decision-support",
    "business-intelligence-analysis",
    "team-leadership-management",
    "corporate-document-production",
}

NEW_UPSTREAMS = {
    "garethmanning/education-agent-skills",
    "mattpocock/skills",
    "mordor-forge/study-skill",
    "toddward/the-learning-skill",
    "k-dense-ai/scientific-agent-skills",
    "michalstrnadel/source-to-skill",
    "dymchenkko/claude-study-agent",
    "phanthanhdieulinh/study-atlas",
}


class LearningAndResearchSkillsTests(unittest.TestCase):
    def test_new_skills_have_no_lint_flags_or_confusable_pairs(self):
        rep = skills.lint_activation()
        for name in sorted(NEW_LEARNING_SKILLS):
            self.assertIn(name, rep["skills"], f"missing skill {name}")
            self.assertEqual(rep["skills"][name]["flags"], [], f"{name}: {rep['skills'][name]['flags']}")
        for pair in rep["pairs"]:
            self.assertNotIn(pair["a"], NEW_LEARNING_SKILLS, f"unexpected overlap: {pair}")
            self.assertNotIn(pair["b"], NEW_LEARNING_SKILLS, f"unexpected overlap: {pair}")

    def test_education_profile_installs_cleanly_in_isolated_home(self):
        lib = skills.load_library()
        groups = {g["id"]: set(g["skills"]) for g in lib["groups"]}
        self.assertIn("learning-research", groups)
        self.assertEqual(groups["learning-research"], NEW_LEARNING_SKILLS)
        self.assertIn("education", lib["profiles"])

        expected = sorted({s for gid in lib["profiles"]["education"]["groups"] for s in groups[gid]})
        with tempfile.TemporaryDirectory() as tmp:
            home = pathlib.Path(tmp)
            try:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = skills.main(["--home", str(home), "install", "--profile", "education"])
                self.assertEqual(rc, 0, out.getvalue())
                rep_out = io.StringIO()
                with contextlib.redirect_stdout(rep_out):
                    skills.main(["--home", str(home), "doctor", "--json"])
                rep = json.loads(rep_out.getvalue())
                for agent_name in ("claude", "codex", "gemini", "antigravity"):
                    self.assertEqual(rep["agents"][agent_name]["installed"], expected, agent_name)
                    self.assertEqual(rep["agents"][agent_name]["problems"], [], agent_name)
            finally:
                for rel in (".claude/skills", ".agents/skills"):
                    folder = home / rel
                    if folder.is_dir():
                        for entry in folder.iterdir():
                            if skills.is_link(entry):
                                skills.remove_link(entry)

    def test_lexical_router_ranks_each_new_learning_skill_first(self):
        prompts = {
            "adaptive-learning-tutor": "Conduza tutoria adaptativa com explicação progressiva, recuperação ativa, prática espaçada e diagnóstico de erros conceituais",
            "exam-preparation": "Analise editais e retificações do concurso, monte matriz rastreável, engenharia de questões e simulados cronometrados",
            "instructional-design": "Desenhe um curso e trilha formativa com Backward Design, ADDIE, taxonomia de Bloom, andragogia e acessibilidade educacional",
            "academic-evidence-research": "Formule pergunta de pesquisa, busca bibliográfica reproduzível, revisão sistemática, vieses, tamanho de efeito, causalidade e verificação de DOIs",
        }
        for expected, prompt in prompts.items():
            top = skills.route(prompt, 3)
            self.assertTrue(top, expected)
            self.assertEqual(top[0]["skill"], expected, f"got {top} for {expected}")

    def test_canonical_skills_do_not_embed_specific_exam_content(self):
        for name in sorted(NEW_LEARNING_SKILLS | ENHANCED_SKILLS):
            folder = ROOT / "skills" / name
            for md in folder.rglob("*.md"):
                text = md.read_text(encoding="utf-8").lower()
                self.assertNotIn("rede sarah", text, f"exam-specific content leaked into {md}")


class ResearchIntelligenceAgentUpdateTests(unittest.TestCase):
    def test_agent_count_preserved_and_research_intelligence_includes_academic_skill(self):
        loaded = {m["name"]: (m, b) for m, b in agents.load_all()}
        self.assertGreaterEqual(len(loaded), 11, "must preserve baseline canonical agents and reject forbidden learning agents")
        for forbidden in ("learning-coach", "socratic-tutor", "academic-researcher", "examiner"):
            self.assertNotIn(forbidden, loaded)

        meta, body = loaded["research-intelligence"]
        self.assertEqual(meta["role"], "investigate")
        self.assertNotIn("edit", meta["capabilities"])
        self.assertNotIn("shell", meta["capabilities"])
        self.assertIn("academic-evidence-research", meta["skills_on_demand"])
        self.assertIn("academic-evidence-research", body)

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "agents"
            written = agents.build(out_dir, only=["research-intelligence"])
            self.assertEqual(len(written), 3)
            codex_data = tomllib.loads((out_dir / "codex" / "research-intelligence.toml").read_text(encoding="utf-8"))
            self.assertEqual(codex_data["name"], "research-intelligence")
            self.assertIn("academic-evidence-research", codex_data["developer_instructions"])
            agy_text = (out_dir / "antigravity" / "research-intelligence.md").read_text(encoding="utf-8")
            self.assertIn("commandExecutionPolicy: off", agy_text)
            self.assertIn("academic-evidence-research", agy_text)
            claude_text = (out_dir / "claude" / "research-intelligence.md").read_text(encoding="utf-8")
            self.assertIn("disallowedTools:", claude_text)
            self.assertIn("academic-evidence-research", claude_text)


class LearningUpstreamsTests(unittest.TestCase):
    def test_all_eight_reviewed_upstreams_are_tracked_with_auto_import_false(self):
        data = json.loads((ROOT / "upstreams.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["sources"]), 109)
        by_repo = {src["repository"].lower(): src for src in data["sources"]}
        self.assertEqual(len(by_repo), len(data["sources"]))
        for repo in sorted(NEW_UPSTREAMS):
            self.assertIn(repo, by_repo, f"missing upstream {repo}")
            self.assertIs(by_repo[repo].get("automatic_import"), False, repo)


if __name__ == "__main__":
    unittest.main()
