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


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = skills.main(list(argv))
    return rc, out.getvalue()


class InstallDoctorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = pathlib.Path(self.tmp.name)
        self.names = sorted(skills.library_skills())

    def tearDown(self):
        # remove links first so cleanup never walks into the library
        for d in (".claude/skills", ".agents/skills"):
            folder = self.home / d
            if folder.is_dir():
                for entry in folder.iterdir():
                    if skills.is_link(entry):
                        skills.remove_link(entry)
        self.tmp.cleanup()

    def doctor(self):
        rc, out = run("--home", str(self.home), "doctor", "--json")
        return rc, json.loads(out)

    def test_install_links_every_skill_and_writes_manifest(self):
        rc, _ = run("--home", str(self.home), "install")
        self.assertEqual(rc, 0)
        for d in (".claude/skills", ".agents/skills"):
            linked = sorted(p.name for p in (self.home / d).iterdir() if skills.is_link(p))
            self.assertEqual(linked, self.names)
        manifest = json.loads((self.home / ".gemini/config/skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["entries"], [{"path": skills.SKILLS_DIR.as_posix()}])
        rc, rep = self.doctor()
        self.assertEqual(rc, 0, rep)
        for agent in rep["agents"].values():
            self.assertEqual(agent["installed"], self.names)
            self.assertEqual(agent["missing"], [])
        rc, out = run("--home", str(self.home), "install")
        self.assertEqual((rc, out), (0, ""), "second install must be a no-op")

    def test_never_overwrites_an_unmanaged_folder_or_foreign_manifest_entry(self):
        victim = self.home / ".claude/skills" / self.names[0]
        victim.mkdir(parents=True)
        (victim / "SKILL.md").write_text("---\nname: x\ndescription: mine\n---\nkeep me\n", encoding="utf-8")
        manifest = self.home / ".gemini/config/skills.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"entries": [{"path": "~/my-skills"}], "inherits": []}), encoding="utf-8")

        rc, out = run("--home", str(self.home), "install")
        self.assertEqual(rc, 1)
        self.assertIn("left untouched", out)
        self.assertFalse(skills.is_link(victim))
        self.assertIn("keep me", (victim / "SKILL.md").read_text(encoding="utf-8"))
        data = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(data["entries"][0], {"path": "~/my-skills"})
        self.assertIn("inherits", data)

        _, rep = self.doctor()
        claude = rep["agents"]["claude"]
        self.assertIn(self.names[0], claude["missing"])
        self.assertIn("copy-diverged", {p["kind"] for p in claude["problems"]})

        run("--home", str(self.home), "uninstall")
        self.assertTrue((victim / "SKILL.md").exists())
        self.assertEqual(json.loads(manifest.read_text(encoding="utf-8"))["entries"], [{"path": "~/my-skills"}])
        self.assertEqual([p.name for p in (self.home / ".agents/skills").iterdir()], [])

    def test_profile_installs_a_subset_and_manifest_uses_include_only(self):
        run("--home", str(self.home), "install", "--profile", "security")
        library = skills.load_library()
        groups = {g["id"]: set(g["skills"]) for g in library["groups"]}
        expected = sorted(groups["appsec"] | groups["infosec"])
        self.assertEqual(sorted(p.name for p in (self.home / ".claude/skills").iterdir()), expected)
        entry = json.loads((self.home / ".gemini/config/skills.json").read_text(encoding="utf-8"))["entries"][0]
        self.assertEqual(len(entry["include_only"]), len(expected))
        _, rep = self.doctor()
        self.assertEqual(rep["agents"]["antigravity"]["installed"], expected)


class LibraryTests(unittest.TestCase):
    def test_every_skill_is_in_exactly_one_group(self):
        library = skills.load_library()
        grouped = [s for g in library["groups"] for s in g["skills"]]
        self.assertEqual(sorted(grouped), sorted(skills.library_skills()))

    def test_catalog_lists_every_skill(self):
        text = skills.render_catalog()
        for name in skills.library_skills():
            self.assertIn(f"(skills/{name}/SKILL.md)", text)

    def test_router_ranks_an_obvious_request(self):
        top = skills.route("Audite WCAG, teclado, foco e leitor de tela do checkout", 3)
        self.assertEqual(top[0]["skill"], "web-accessibility-audit")

    def test_route_check_scores_the_suite_with_cut_descriptions(self):
        full, head = skills.route_check(), skills.route_check(60)
        self.assertEqual(full["cases"], head["cases"])
        self.assertGreater(full["cases"], 30)
        # floors from 2026-12-12; a description change that drops below them needs a reason
        self.assertGreaterEqual(full["top3"], 36)
        self.assertGreaterEqual(head["top3"], 35)

    def test_no_description_risks_name_only_listing(self):
        for name, info in skills.library_skills().items():
            self.assertLessEqual(len(info["description"]), 295, name)


class FocusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = pathlib.Path(self.tmp.name)
        self.settings = self.project / ".claude" / "settings.local.json"

    def tearDown(self):
        self.tmp.cleanup()

    def overrides(self):
        return json.loads(self.settings.read_text(encoding="utf-8")).get("skillOverrides", {})

    def test_focus_keeps_profile_and_core_and_names_the_rest(self):
        self.settings.parent.mkdir()
        before = {"model": "x", "skillOverrides": {
            "logo-design": "off", "exam-preparation": "name-only", "web-motion-engineer": "on", "not-ours": "name-only"}}
        self.settings.write_text(json.dumps(before), encoding="utf-8")
        rc, _ = run("focus", "--profile", "web", "--project", str(self.project))
        self.assertEqual(rc, 0)
        o = self.overrides()
        keep = set(skills.selected_skills("web", None)) | set(skills.selected_skills("core", None))
        for name in skills.library_skills():
            if name in before["skillOverrides"]:
                self.assertEqual(o[name], before["skillOverrides"][name], name)   # hand-set values survive
            elif name in keep:
                self.assertNotIn(name, o)
            else:
                self.assertEqual(o[name], "name-only")
        first = self.settings.read_text(encoding="utf-8")
        run("focus", "--profile", "web", "--project", str(self.project))
        self.assertEqual(self.settings.read_text(encoding="utf-8"), first)      # idempotent
        run("focus", "--profile", "creative", "--project", str(self.project))   # switching profiles
        run("focus", "--clear", "--project", str(self.project))
        self.assertEqual(json.loads(self.settings.read_text(encoding="utf-8")), before)   # exact restore
        self.assertFalse((self.project / ".claude" / "skills-focus.json").exists())

    def test_clear_removes_a_settings_file_it_created(self):
        run("focus", "--profile", "web", "--project", str(self.project))
        self.assertTrue(self.settings.exists())
        run("focus", "--clear", "--project", str(self.project))
        self.assertFalse(self.settings.exists())

    def test_focus_refuses_the_home_directory(self):
        with self.assertRaises(SystemExit):
            run("focus", "--profile", "web", "--project", str(pathlib.Path.home()))

    def test_focus_dry_run_writes_nothing(self):
        run("focus", "--profile", "engineering", "--project", str(self.project), "--dry-run")
        self.assertFalse(self.settings.exists())

    def test_core_profile_lists_skills_directly(self):
        core = skills.selected_skills("core", None)
        self.assertIn("engineering-tdd-implementer", core)
        self.assertIn("frontend-visual-qa", core)


if __name__ == "__main__":
    unittest.main()
