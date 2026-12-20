"""Deterministic offline tests for learning science, exam prep, instructional design, career and academic research skills."""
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
    "career-development-and-interviews",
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

PRIVATE_LEAK_MARKERS = ("rede sarah", "sicoob", "cofen", "confef")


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
            "career-development-and-interviews": "Analise requisitos obrigatórios e desejáveis desta vaga, cruze lacunas de competência, portfólio verificável, curadoria de cursos e simulação de entrevista",
            "academic-evidence-research": "Formule pergunta de pesquisa, busca bibliográfica reproduzível, revisão sistemática, vieses, tamanho de efeito, causalidade e verificação de DOIs",
        }
        for expected, prompt in prompts.items():
            top = skills.route(prompt, 3)
            self.assertTrue(top, expected)
            self.assertEqual(top[0]["skill"], expected, f"got {top} for {expected}")

    def test_canonical_skills_and_agents_do_not_embed_private_personal_or_exam_data(self):
        for name in sorted(NEW_LEARNING_SKILLS | ENHANCED_SKILLS):
            folder = ROOT / "skills" / name
            for md in folder.rglob("*.md"):
                text = md.read_text(encoding="utf-8").lower()
                for marker in PRIVATE_LEAK_MARKERS:
                    self.assertNotIn(marker, text, f"private marker {marker!r} leaked into {md}")
        for agent_name in ("learning-assessor", "learning-architect", "leadership-coach", "research-intelligence"):
            md = ROOT / "agents" / agent_name / "AGENT.md"
            text = md.read_text(encoding="utf-8").lower()
            for marker in PRIVATE_LEAK_MARKERS:
                self.assertNotIn(marker, text, f"private marker {marker!r} leaked into {md}")


class LearningAgentsTests(unittest.TestCase):
    def test_learning_agents_isolation_and_multiplatform_build(self):
        loaded = {m["name"]: (m, b) for m, b in agents.load_all()}
        self.assertGreaterEqual(len(loaded), 13)
        for forbidden in ("learning-coach", "socratic-tutor", "academic-researcher", "soft-skills-coach"):
            self.assertNotIn(forbidden, loaded)

        # research-intelligence preserves read+web & academic-evidence-research
        ri_meta, ri_body = loaded["research-intelligence"]
        self.assertEqual(ri_meta["role"], "investigate")
        self.assertNotIn("edit", ri_meta["capabilities"])
        self.assertNotIn("shell", ri_meta["capabilities"])
        self.assertIn("academic-evidence-research", ri_meta["skills_on_demand"])
        self.assertIn("academic-evidence-research", ri_body)

        # learning-assessor must be strictly isolated read-only (no edit, shell, web, delegate)
        la_meta, _ = loaded["learning-assessor"]
        self.assertEqual(la_meta["role"], "verify")
        self.assertEqual(la_meta["capabilities"], ["read"])
        self.assertIn("exam-preparation", la_meta["skills_preload"])
        self.assertIn("adaptive-learning-tutor", la_meta["skills_preload"])

        # learning-architect must be read+web only (no edit, shell)
        arch_meta, _ = loaded["learning-architect"]
        self.assertEqual(arch_meta["role"], "investigate")
        self.assertEqual(set(arch_meta["capabilities"]), {"read", "web"})
        self.assertIn("instructional-design", arch_meta["skills_preload"])

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "agents"
            written = agents.build(out_dir, only=["research-intelligence", "learning-assessor", "learning-architect"])
            self.assertEqual(len(written), 9)
            codex_la = tomllib.loads((out_dir / "codex" / "learning-assessor.toml").read_text(encoding="utf-8"))
            self.assertEqual(codex_la["name"], "learning-assessor")
            agy_la = (out_dir / "antigravity" / "learning-assessor.md").read_text(encoding="utf-8")
            self.assertIn("commandExecutionPolicy: off", agy_la)
            claude_la = (out_dir / "claude" / "learning-assessor.md").read_text(encoding="utf-8")
            self.assertIn("disallowedTools:", claude_la)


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
