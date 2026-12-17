"""The shared guide: assembly by family, drift, orphans and a command line that never acts by surprise."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import skills  # noqa: E402
import sync_skill_references as sync  # noqa: E402


def call(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = sync.main(list(argv))
        except SystemExit as e:
            code = e.code
    return code, out.getvalue() + err.getvalue()


class SandboxTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(sync._guide.cache_clear)
        self.addCleanup(sync._library.cache_clear)
        self.root = pathlib.Path(self.tmp.name).resolve()
        (self.root / "docs/quality-gates").mkdir(parents=True)
        (self.root / "docs/quality-gates.md").write_text(
            "# Core\n\n<!-- docs-only -->\nmaintainers\n<!-- /docs-only -->\nA\n<!-- part:x -->\nB\n", encoding="utf-8")
        for fam in ("engineering", "analysis"):
            (self.root / f"docs/quality-gates/{fam}.md").write_text(f"intro\n\n<!-- part:x -->\n{fam} part\n", encoding="utf-8")
        (self.root / "docs/evaluation.md").write_text("# Evaluation\nnew\n", encoding="utf-8")
        (self.root / "library.json").write_text(json.dumps({
            "guide_families": {"engineering": {"groups": ["g"]}, "analysis": {"skills": ["b"]}},
            "groups": [{"id": "g", "skills": ["a", "b"]}]}), encoding="utf-8")
        for s in ("a", "b"):
            d = self.root / "skills" / s / "references"
            d.mkdir(parents=True)
            (d.parent / "SKILL.md").write_text("[g](references/quality-gates.md)", encoding="utf-8")
            (d / "quality-gates.md").write_text("old", encoding="utf-8")
        self.orphan = self.root / "skills/a/references/evaluation.md"
        self.orphan.write_text("# Evaluation\nancient\n", encoding="utf-8")

    def snapshot(self):
        return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def test_help_and_unknown_arguments_change_nothing(self):
        before = self.snapshot()
        for argv, code in ((["--help"], 0), (["--chek"], 2), (["--pru"], 2), (["extra"], 2), (["--check", "--prune"], 2)):
            self.assertEqual(call("--root", str(self.root), *argv)[0], code, argv)
            self.assertEqual(self.snapshot(), before, argv)

    def test_check_reports_and_writes_nothing(self):
        before = self.snapshot()
        code, out = call("--root", str(self.root), "--check")
        self.assertEqual(code, 1)
        self.assertIn("stale: skills/a/references/quality-gates.md", out)
        self.assertIn("orphan: skills/a/references/evaluation.md", out)
        self.assertEqual(self.snapshot(), before)

    def test_sync_writes_each_family_and_keeps_orphans_until_prune(self):
        self.assertEqual(call("--root", str(self.root))[0], 1)
        guide = lambda s: (self.root / f"skills/{s}/references/quality-gates.md").read_text(encoding="utf-8")
        self.assertEqual(guide("a"), "# Core\n\nA\nengineering part\nB\n")
        self.assertIn("analysis part", guide("b"))
        self.assertTrue(self.orphan.exists())
        self.assertEqual(call("--root", str(self.root), "--prune")[0], 0)
        self.assertFalse(self.orphan.exists())
        self.assertEqual(call("--root", str(self.root), "--check")[0], 0)

    def test_prune_never_deletes_a_file_that_is_not_shared(self):
        own = self.root / "skills/a/references/own.md"
        own.write_text("mine", encoding="utf-8")
        _, out = call("--root", str(self.root), "--prune")
        self.assertTrue(own.exists())
        self.assertIn("unlinked: skills/a/references/own.md", out)

    def test_prune_spares_same_name_files_that_are_the_skills_own(self):
        refs = self.root / "skills/a/references"
        nested = refs / "rag/evaluation.md"
        nested.parent.mkdir()
        nested.write_text("# Evaluation\nnested domain file", encoding="utf-8")
        own = self.root / "skills/b/references/evaluation.md"
        own.write_text("# How to evaluate retrieval\n", encoding="utf-8")
        call("--root", str(self.root), "--prune")
        self.assertTrue(nested.exists() and own.exists())
        self.assertFalse(self.orphan.exists())

    def test_a_linked_file_of_the_skill_is_never_overwritten(self):
        own = self.root / "skills/b/references/evaluation.md"
        own.write_text("# How to evaluate retrieval\n", encoding="utf-8")
        (self.root / "skills/b/SKILL.md").write_text("[e](references/evaluation.md)", encoding="utf-8")
        for argv in ([], ["--prune"]):
            code, out = call("--root", str(self.root), *argv)
            self.assertEqual((code, own.read_text(encoding="utf-8")), (1, "# How to evaluate retrieval\n"))
            self.assertIn("conflict: skills/b/references/evaluation.md", out)

    def test_a_mention_in_any_syntax_spares_the_file(self):
        for text in ("[e]( references/evaluation.md )", "see `references/evaluation.md`", '<a href="references/evaluation.md">e</a>'):
            (self.root / "skills/a/SKILL.md").write_text(text, encoding="utf-8")
            call("--root", str(self.root), "--prune")
            self.assertTrue(self.orphan.exists(), text)

    def test_reference_style_links_reach_a_file(self):
        (self.root / "skills/a/SKILL.md").write_text(
            "[g](references/quality-gates.md) and [e][ev]\n\n[ev]: references/evaluation.md\n", encoding="utf-8")
        call("--root", str(self.root), "--prune")
        self.assertEqual(self.orphan.read_text(encoding="utf-8"), "# Evaluation\nnew\n")

    def test_a_family_with_a_missing_or_extra_part_is_refused(self):
        with self.assertRaises(ValueError):
            sync.assemble("<!-- part:x -->\n<!-- part:y -->\n", "<!-- part:x -->\none\n")
        with self.assertRaises(ValueError):
            sync.assemble("<!-- part:x -->\n", "<!-- part:x -->\none\n<!-- part:z -->\ntwo\n")


class LibraryTests(unittest.TestCase):
    def test_every_family_assembles_without_markers_or_docs_links(self):
        for fam in skills.load_library()["guide_families"]:
            text = sync._guide(ROOT, fam).decode("utf-8")
            self.assertNotIn("<!--", text, fam)
            self.assertNotIn("](", text, fam)
            self.assertIn("## Final report", text, fam)
            self.assertRegex(text, r"(?m)^5\. \*\*Keep evidence proportional", fam)

    def test_the_analysis_guide_asks_for_no_screen(self):
        text = sync._guide(ROOT, "analysis").decode("utf-8")
        for word in ("DPR", "Playwright", "breakpoint", "CSS"):
            self.assertNotIn(word, text)

    def test_family_entries_name_real_skills_and_groups_once(self):
        lib = skills.load_library()
        groups = [g for f in lib["guide_families"].values() for g in f["groups"]]
        named = [s for f in lib["guide_families"].values() for s in f["skills"]]
        self.assertEqual(sorted(groups), sorted(g["id"] for g in lib["groups"]))
        self.assertEqual(len(named), len(set(named)))
        self.assertLessEqual(set(named), set(skills.library_skills()))


class BoundaryTests(unittest.TestCase):
    LIB = {"design-system-architect", "web-conversion-ux", "this-one"}

    def test_exclusions_pass(self):
        for d in ("Use when designing; for funnel friction alone use web-conversion-ux.",
                  "Use ao desenhar; para fricção no funil, use web-conversion-ux.",
                  "Use when auditing; not as generic visual polish.", "Use when auditing; not for tokens."):
            self.assertTrue(skills.states_boundary("this-one", d, self.LIB), d)

    def test_companions_and_loose_wording_still_alert(self):
        for d in ("Use when designing. Then use web-conversion-ux.", "Use for landing pages and use web-conversion-ux.",
                  "Full systems go to design-system-architect, tokens to design-system-architect.",
                  "Audits that build on web-conversion-ux results. Use when auditing.",
                  "Use when auditing; for tokens use some-other-skill.", "Use when auditing; for audits use this-one."):
            self.assertFalse(skills.states_boundary("this-one", d, self.LIB), d)


if __name__ == "__main__":
    unittest.main()
