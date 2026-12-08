"""User-scope agent install writes only its own files, keeps others' files and never auto-runs agents."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agents  # noqa: E402


class UserInstall(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_install_writes_native_files_with_owner_line_and_explicit_only_description(self):
        agents.install_user(self.home)
        names = [m["name"] for m, _ in agents.load_all()]
        for n in names:
            claude = (self.home / ".claude/agents" / f"{n}.md").read_text(encoding="utf-8")
            self.assertTrue(claude.startswith("---\n"))
            front = claude.split("\n---\n", 1)[0]
            self.assertIn(agents.EXPLICIT.strip(), front)
            self.assertIn(agents.OWNER, claude.split("\n---\n", 1)[1].splitlines()[0])
            codex = (self.home / ".codex/agents" / f"{n}.toml").read_text(encoding="utf-8")
            self.assertTrue(codex.startswith("# " + agents.OWNER))
            self.assertIn(agents.EXPLICIT.strip(), codex)
            agy = (self.home / ".gemini/config/agents" / f"{n}.md").read_text(encoding="utf-8")
            self.assertTrue(agy.startswith("---\n"))
        self.assertTrue(all(line.startswith("ok") for line in agents.install_user(self.home)))

    def test_foreign_and_other_checkout_files_are_left_untouched(self):
        d = self.home / ".claude/agents"
        d.mkdir(parents=True)
        foreign = d / "security-auditor.md"
        foreign.write_text("---\nname: security-auditor\ndescription: mine\n---\nmine\n", encoding="utf-8")
        other = d / "visual-critic.md"
        other.write_text(f"---\nname: x\n---\n<!-- {agents.OWNER} source=C:\elsewhere (x) -->\n", encoding="utf-8")
        report = agents.install_user(self.home, platforms=("claude",))
        self.assertIn("mine", foreign.read_text(encoding="utf-8"))
        self.assertIn("elsewhere", other.read_text(encoding="utf-8"))
        self.assertTrue(any("foreign" in r for r in report) and any("other-checkout" in r for r in report))
        agents.uninstall_user(self.home, platforms=("claude",))
        self.assertTrue(foreign.exists() and other.exists())
        self.assertFalse((d / "verification-engineer.md").exists())

    def test_dry_run_writes_nothing(self):
        agents.install_user(self.home, dry=True)
        self.assertFalse((self.home / ".claude").exists())


if __name__ == "__main__":
    unittest.main()
