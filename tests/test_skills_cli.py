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


if __name__ == "__main__":
    unittest.main()
