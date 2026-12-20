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


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = agents.main(list(argv))
    return rc, out.getvalue() + err.getvalue()


def frontmatter(text):
    assert text.startswith("---\n")
    return text.split("---\n", 2)[1]


class CanonicalAgentTests(unittest.TestCase):
    def test_all_agents_validate(self):
        rc, out = run("check")
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(agents.load_all()), 21)

    def test_rules_reject_unsafe_combinations(self):
        skills = agents.library_skills()
        meta, body = agents.load_all(["independent-reviewer"])[0]
        bad = dict(meta, capabilities=["read", "shell"])
        self.assertTrue(any("approving agent" in e for e in agents.validate(meta["name"], bad, body, skills)))
        bad = dict(meta, role="verify", capabilities=["read", "edit"], isolation="none")
        self.assertTrue(any("worktree" in e for e in agents.validate(meta["name"], bad, body, skills)))
        bad = dict(meta, typo_key=1)
        self.assertTrue(any("unknown keys" in e for e in agents.validate(meta["name"], bad, body, skills)))
        bad = dict(meta, skills_preload=["no-such-skill"])
        self.assertTrue(any("unknown skill" in e for e in agents.validate(meta["name"], bad, body, skills)))
        self.assertTrue(any("Limits" in e for e in agents.validate(meta["name"], meta, body.replace("## Limits", ""), skills)))
        # Controlled delegation safety invariants: never allow edit or delegate on workflow-authorized agents
        bad = dict(meta, role="verify", capabilities=["read", "edit"], isolation="worktree", delegation_policy="workflow-authorized")
        self.assertTrue(any("edit or delegate" in e for e in agents.validate(meta["name"], bad, body, skills)))
        bad = dict(meta, role="verify", capabilities=["read", "delegate"], delegation_policy="workflow-authorized")
        self.assertTrue(any("edit or delegate" in e for e in agents.validate(meta["name"], bad, body, skills)))
        bad = dict(meta, role="investigate", capabilities=["read"], delegation_policy="workflow-authorized")
        self.assertTrue(any("role approve or verify" in e for e in agents.validate(meta["name"], bad, body, skills)))


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = pathlib.Path(self.tmp.name) / "out"
        rc, msg = run("build", "--out", str(self.out))
        self.assertEqual(rc, 0, msg)
        self.metas = {m["name"]: m for m, _ in agents.load_all()}

    def tearDown(self):
        self.tmp.cleanup()

    def test_build_is_deterministic(self):
        first = {p: p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        rc, msg = run("build", "--out", str(self.out))
        self.assertEqual(rc, 0, msg)
        second = {p: p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        self.assertEqual(first, second)

    def test_build_refuses_foreign_folder(self):
        foreign = pathlib.Path(self.tmp.name) / "foreign"
        foreign.mkdir()
        (foreign / "keep.txt").write_text("mine", encoding="utf-8")
        rc, msg = run("build", "--out", str(foreign))
        self.assertEqual(rc, 1)
        self.assertTrue((foreign / "keep.txt").exists())

    def test_claude_tools_follow_capabilities(self):
        for name, meta in self.metas.items():
            fm = frontmatter((self.out / "claude" / f"{name}.md").read_text(encoding="utf-8"))
            tools = next(l for l in fm.splitlines() if l.startswith("tools:"))
            denied = next((l for l in fm.splitlines() if l.startswith("disallowedTools:")), "")
            for cap, ids in agents.CLAUDE_TOOLS.items():
                for tool in ids:
                    if cap in meta["capabilities"]:
                        self.assertIn(tool, tools, (name, tool))
                    else:
                        self.assertNotIn(tool, tools.split(":", 1)[1].replace(",", " ").split(), (name, tool))
                        self.assertIn(tool, denied, (name, tool))

    def test_codex_toml_parses_and_keeps_shell_for_reading(self):
        for name, meta in self.metas.items():
            data = tomllib.loads((self.out / "codex" / f"{name}.toml").read_text(encoding="utf-8"))
            for key in ("name", "description", "developer_instructions"):
                self.assertTrue(data.get(key), (name, key))
            self.assertIn("## Shared contract", data["developer_instructions"])
            # disabling the shell leaves a Codex agent unable to read files (observed 2026-12-06)
            self.assertNotIn("features", data, name)

    def test_antigravity_tools_are_explicit_and_known(self):
        known = agents.AGY_REGISTRY  # names the agy 1.5.23 agent registry accepted
        for name, meta in self.metas.items():
            fm = frontmatter((self.out / "antigravity" / f"{name}.md").read_text(encoding="utf-8"))
            tools = [l.strip()[2:] for l in fm.splitlines() if l.startswith("  - ")]
            self.assertTrue(tools, name)  # an omitted list means no tools at all
            self.assertLessEqual(set(tools), known, name)
            if "edit" not in meta["capabilities"]:
                self.assertFalse(set(tools) & set(agents.AGY_TOOLS["edit"]), name)
            self.assertIn("subagent: true", fm)

    def test_stage_refuses_home(self):
        rc, _ = run("stage", str(pathlib.Path.home()))
        self.assertEqual(rc, 1)

    def test_stage_writes_project_scoped_folders_only(self):
        ws = pathlib.Path(self.tmp.name) / "ws"
        ws.mkdir()
        rc, out = run("stage", str(ws), "--agent", "independent-reviewer")
        self.assertEqual(rc, 0, out)
        written = sorted(p.relative_to(ws).as_posix() for p in ws.rglob("*") if p.is_file())
        self.assertEqual(written, [".agents/agents/independent-reviewer.md",
                                   ".claude/agents/independent-reviewer.md",
                                   ".codex/agents/independent-reviewer.toml"])


if __name__ == "__main__":
    unittest.main()
