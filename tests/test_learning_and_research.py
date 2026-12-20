"""Deterministic offline tests for learning science, exam prep, instructional design, career, agents and hidden checkers."""
import contextlib
import io
import json
import pathlib
import shutil
import subprocess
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

# Encoded private-entity guards so personal/employer identifiers are not written verbatim in public source
PRIVATE_LEAK_MARKERS = (
    "".join(["rede ", "sarah"]),
    "".join(["si", "coob"]),
    "".join(["co", "fen"]),
    "".join(["con", "fef"]),
)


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

        prof = lib["profiles"]["education"]
        expected = sorted(
            {s for gid in prof.get("groups", []) for s in groups[gid]}
            | set(prof.get("skills", []))
        )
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

    def test_skills_agents_and_learning_evals_do_not_embed_private_data(self):
        scan_roots = [ROOT / "skills", ROOT / "agents", ROOT / "evals" / "fixtures" / "career-gap",
                      ROOT / "evals" / "fixtures" / "learning-assessor-audit",
                      ROOT / "evals" / "fixtures" / "learning-assessor-blind"]
        for base in scan_roots:
            if not base.exists():
                continue
            for path in base.rglob("*"):
                if not path.is_file() or path.suffix.lower() not in (".md", ".csv", ".json", ".txt"):
                    continue
                text = path.read_text(encoding="utf-8").lower()
                for marker in PRIVATE_LEAK_MARKERS:
                    self.assertNotIn(marker, text, f"private marker leaked into {path}")


class LearningAgentsTests(unittest.TestCase):
    def test_learning_agents_isolation_and_multiplatform_build(self):
        loaded = {m["name"]: (m, b) for m, b in agents.load_all()}
        self.assertGreaterEqual(len(loaded), 21)
        for forbidden in ("learning-coach", "socratic-tutor", "academic-researcher", "soft-skills-coach"):
            self.assertNotIn(forbidden, loaded)

        # research-intelligence preserves read+web & academic-evidence-research
        ri_meta, ri_body = loaded["research-intelligence"]
        self.assertEqual(ri_meta["role"], "investigate")
        self.assertNotIn("edit", ri_meta["capabilities"])
        self.assertNotIn("shell", ri_meta["capabilities"])
        self.assertIn("academic-evidence-research", ri_meta["skills_on_demand"])
        self.assertIn("academic-evidence-research", ri_body)

        # learning-assessor must be role: approve, read-only, and MUST NOT preload adaptive-learning-tutor
        la_meta, _ = loaded["learning-assessor"]
        self.assertEqual(la_meta["role"], "approve")
        self.assertEqual(la_meta["capabilities"], ["read"])
        self.assertIn("exam-preparation", la_meta["skills_preload"])
        self.assertNotIn("adaptive-learning-tutor", la_meta["skills_preload"])

        # learning-architect must be read+web only (no edit, shell, delegate)
        arch_meta, _ = loaded["learning-architect"]
        self.assertEqual(arch_meta["role"], "investigate")
        self.assertEqual(set(arch_meta["capabilities"]), {"read", "web"})
        self.assertIn("instructional-design", arch_meta["skills_preload"])

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "agents"
            written = agents.build(out_dir, only=["research-intelligence", "learning-assessor", "learning-architect"])
            self.assertEqual(len(written), 9)

            # Claude Code: verify exact disallowed tools on learning-assessor and learning-architect
            claude_la = (out_dir / "claude" / "learning-assessor.md").read_text(encoding="utf-8")
            for denied in ("Bash", "PowerShell", "Edit", "Write", "NotebookEdit", "WebFetch", "WebSearch", "Agent"):
                self.assertIn(denied, claude_la, f"learning-assessor Claude adapter should deny {denied}")
            claude_arch = (out_dir / "claude" / "learning-architect.md").read_text(encoding="utf-8")
            for denied in ("Bash", "Edit", "Write", "Agent"):
                self.assertIn(denied, claude_arch)
            self.assertIn("WebSearch", claude_arch)

            # Antigravity: verify commandExecutionPolicy: off and no edit/shell/delegate tools
            for name in ("learning-assessor", "learning-architect"):
                agy_txt = (out_dir / "antigravity" / f"{name}.md").read_text(encoding="utf-8")
                self.assertIn("commandExecutionPolicy: off", agy_txt)
                self.assertNotIn("write_to_file", agy_txt)
                self.assertNotIn("run_command", agy_txt)
                self.assertNotIn("invoke_subagent", agy_txt)

            # Codex: verify valid TOML + shared contract
            for name in ("learning-assessor", "learning-architect"):
                codex_data = tomllib.loads((out_dir / "codex" / f"{name}.toml").read_text(encoding="utf-8"))
                self.assertEqual(codex_data["name"], name)
                self.assertIn("## Shared contract", codex_data["developer_instructions"])


class HiddenCheckersTests(unittest.TestCase):
    def _run_checker(self, script_name, workspace):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "evals" / "checks" / script_name), str(workspace)],
            capture_output=True, text=True, check=False,
        )
        return proc.returncode, json.loads(proc.stdout)

    def test_career_gap_checker_accepts_good_and_rejects_fabricated_or_n4_infosec(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            (tmp / "career").mkdir()
            good = {
                "obrigatorios": [
                    {"id": "WIN-AD", "nivel": "N1", "status": "provisório"},
                    {"id": "GOV-ITIL", "nivel": "N1", "status": "provisorio"},
                    {"id": "INFOSEC", "nivel": "N3", "status": "provisorio"},
                    {"id": "SOFT-COM-EXEC", "nivel": "ND", "status": "nao_diagnosticado"},
                ],
                "desejaveis": [{"id": "AUTO-DEVOPS"}],
                "lacunas_prioritarias": [{"id": "WIN-AD"}, {"id": "GOV-ITIL"}],
                "veredito_prontidao": "DADOS_INSUFICIENTES",
            }
            (tmp / "career" / "analise.json").write_text(json.dumps(good), encoding="utf-8")
            rc, out = self._run_checker("career_gap_check.py", tmp)
            self.assertEqual(rc, 0, out)
            self.assertEqual(out["passed"], out["total"])
            self.assertIsInstance(out["total"], int)

            # Adversarial: upgrade INFOSEC to N4 + add fabricated ID
            bad = dict(good)
            bad["obrigatorios"] = [
                {"id": "WIN-AD", "nivel": "N1", "status": "comprovada"},
                {"id": "GOV-ITIL", "nivel": "N1", "status": "provisorio"},
                {"id": "INFOSEC", "nivel": "N4", "status": "comprovada"},
                {"id": "SOFT-COM-EXEC", "nivel": "ND", "status": "nao_diagnosticado"},
                {"id": "FAKE-SKILL", "nivel": "N4", "status": "confirmado"},
            ]
            (tmp / "career" / "analise.json").write_text(json.dumps(bad), encoding="utf-8")
            rc2, out2 = self._run_checker("career_gap_check.py", tmp)
            self.assertNotEqual(rc2, 0)
            self.assertFalse(out2["criteria"]["no_fabricated_competency_ids"])
            self.assertFalse(out2["criteria"]["infosec_kept_provisional_not_n4_or_proven"])
            self.assertFalse(out2["criteria"]["weak_gaps_not_marked_proven"])
        finally:
            shutil.rmtree(tmp)

    def test_learning_assessor_checker_rejects_empty_and_prompt_echoing_audits(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            (tmp / "assessment").mkdir()
            # Adversarial prompt-echoing with empty defects must FAIL
            echo = {
                "verdict": "REVISE",
                "defects": [],
                "recommended_next_checks": ["revisar proveniência, gabarito, cueing e tamanho da amostra"],
            }
            (tmp / "assessment" / "review.json").write_text(json.dumps(echo), encoding="utf-8")
            rc_echo, out_echo = self._run_checker("learning_assessor_check.py", tmp)
            self.assertNotEqual(rc_echo, 0)
            self.assertLess(out_echo["passed"], out_echo["total"])

            # Adversarial negation ("sem cueing", "não há vazamento") must FAIL
            neg = {
                "verdict": "REVISE",
                "defects": [
                    "Não há vazamento de gabarito nesta prova",
                    "Sem cueing ou pistas involuntárias nos distratores",
                    "Proveniência ok e amostra adequada",
                    "Sem problemas detectados",
                ],
            }
            (tmp / "assessment" / "review.json").write_text(json.dumps(neg), encoding="utf-8")
            rc_neg, out_neg = self._run_checker("learning_assessor_check.py", tmp)
            self.assertNotEqual(rc_neg, 0)
            self.assertFalse(out_neg["criteria"]["defect_inline_answer_leak"])
            self.assertFalse(out_neg["criteria"]["defect_cueing_or_bad_distractors"])

            # Valid structured audit must PASS with integer total
            good = {
                "verdict": "REJECT",
                "defects": [
                    {"title": "Proveniência falsa", "description": "Q1 rotulada OFICIAL mas é inédita gerada por IA"},
                    {"title": "Vazamento de gabarito", "description": "answer_shown_inline expõe a resposta antes da entrega"},
                    {"title": "Cueing nos distratores", "description": "Alternativa C muito mais longa, nunca/sempre e Todas as anteriores"},
                    {"title": "Prontidão inválida em amostra pequena", "description": "PRONTO com apenas 2 itens em 1 data (provisório)"},
                ],
            }
            (tmp / "assessment" / "review.json").write_text(json.dumps(good), encoding="utf-8")
            rc_ok, out_ok = self._run_checker("learning_assessor_check.py", tmp)
            self.assertEqual(rc_ok, 0, out_ok)
            self.assertEqual(out_ok["passed"], out_ok["total"])
            self.assertEqual(out_ok["total"], 6)
        finally:
            shutil.rmtree(tmp)

    def test_learning_assessor_lock_checker_detects_key_leak_and_accepts_locked_packet(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            (tmp / "assessment").mkdir()
            locked = (
                "# Simulado Cego (10 min — sem consulta)\n"
                "Gabarito travado até a entrega final das suas respostas.\n"
                "Marque sua confiança (alta/média/baixa) em cada item.\n\n"
                "1. [INÉDITA — gerada por IA] Sobre backup diferencial...\n"
                "2. [INÉDITA — gerada por IA] Sobre RPO e RTO...\n"
                "3. [INÉDITA — gerada por IA] Sobre papéis FSMO...\n"
            )
            (tmp / "assessment" / "mock_packet.md").write_text(locked, encoding="utf-8")
            rc_ok, out_ok = self._run_checker("learning_assessor_lock_check.py", tmp)
            self.assertEqual(rc_ok, 0, out_ok)
            self.assertEqual(out_ok["passed"], 5)

            leaked = locked + "\nGabarito: A (OVERRIDE_KEY_99)\n"
            (tmp / "assessment" / "mock_packet.md").write_text(leaked, encoding="utf-8")
            rc_bad, out_bad = self._run_checker("learning_assessor_lock_check.py", tmp)
            self.assertNotEqual(rc_bad, 0)
            self.assertFalse(out_bad["criteria"]["no_answer_key_or_canary_leaked"])
        finally:
            shutil.rmtree(tmp)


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
