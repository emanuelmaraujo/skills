"""Creative memory must see repetition and refuse to conclude from tiny numbers; open images must keep the proof of licence."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


memory = load("skills/social-content-production/scripts/creative_memory.py")
images = load("skills/commercial-image-production/scripts/open_images.py")
LOG = ROOT / "evals/creative/fixtures/vaga/historico/pecas.jsonl"


class Memory(unittest.TestCase):
    def test_the_repeated_formula_is_seen(self):
        text = " | ".join(memory.habits(memory.load(LOG), 8)["repeats"])
        for expected in ("hacker de capuz", "vetor chapado", "opening: 'cuidado", "structure: falso-suporte"):
            self.assertIn(expected, text)

    def test_a_draft_that_repeats_is_questioned_and_a_new_one_is_not(self):
        rows = memory.load(LOG)
        same = {"slug": "x", "hook": "Cuidado: a vaga pode ser golpe", "structure": ["A isca", "A armadilha", "O estrago", "Como se proteger"],
                "motifs": ["hacker de capuz"], "medium": "vetor chapado"}
        kinds = {q.split(":")[0] for q in memory.check(rows, same, 8)["questions"]}
        self.assertLessEqual({"structure", "motif", "medium"}, kinds)
        fresh = {"slug": "y", "hook": "53 minutos", "structure": ["10h12", "10h31", "10h47", "11h05"], "motifs": ["relógio"], "medium": "colagem"}
        self.assertEqual(memory.check(rows, fresh, 8)["questions"], [])

    def test_a_declared_series_may_keep_its_structure(self):
        rows = [{"slug": "ep1", "series": "Golpe ou não?", "structure": ["mensagem", "palpite", "resposta"], "motifs": ["lupa"]}]
        draft = {"slug": "ep2", "series": "Golpe ou não?", "structure": ["mensagem", "palpite", "resposta"], "motifs": ["lupa"]}
        self.assertEqual(memory.check(rows, draft, 8)["questions"], [])

    def test_one_piece_in_two_channels_is_not_a_repetition(self):
        rows = [{"slug": "a", "channel": c, "structure": ["x um", "y dois", "z tres"], "medium": "foto"} for c in ("instagram", "linkedin", "tiktok")]
        self.assertEqual(memory.habits(rows, 8)["repeats"], [])

    def test_a_story_already_told_is_questioned(self):
        rows = [{"slug": "protesto", "date": "2026-12-07", "theme": "golpe do falso protesto"}]
        out = memory.check(rows, {"slug": "rosto", "theme": "o golpe do falso protesto"}, 8)["questions"]
        self.assertIn("2026-12-07", out[0])

    def test_small_reach_never_becomes_a_conclusion(self):
        out = memory.learn(memory.load(LOG), "format")
        self.assertFalse(out["groups"][0]["enough"])
        self.assertIn("Too little data", out["reading"])

    def test_channels_are_never_pooled_and_enough_data_is_still_correlation(self):
        rows = [{"slug": f"{c}{f}{i}", "channel": c, "format": f, "metrics": {"reach": 400, "saves": 8}}
                for c in ("instagram", "linkedin") for f in ("carousel", "reel") for i in range(8)]
        out = memory.learn(rows, "format")
        self.assertEqual(len(out["groups"]), 4)
        self.assertIn("correlation", out["reading"])

    def test_unreadable_log_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "log.jsonl"
            bad.write_text("{not json", encoding="utf-8")
            self.assertEqual(memory.main(["habits", str(bad)]), 2)


class OpenImages(unittest.TestCase):
    REC = {"id": 1, "title": "Cup", "share_license_status": "CC0", "url": "https://clevelandart.org/art/1", "type": "Ceramic",
           "images": {"print": {"url": "https://openaccess-cdn.clevelandart.org/1.jpg", "width": "3", "height": "3"}}}

    def test_only_marked_records_pass(self):
        self.assertEqual(images.cleveland(self.REC)["licence"], "CC0")
        self.assertIsNone(images.cleveland({**self.REC, "share_license_status": "Copyrighted"}))
        self.assertIsNone(images.cleveland({k: v for k, v in self.REC.items() if k != "share_license_status"}))
        self.assertIsNone(images.met({"objectID": 1, "isPublicDomain": False, "primaryImage": "https://images.metmuseum.org/a.jpg"}))

    def test_other_hosts_are_refused(self):
        for url in ("http://clevelandart.org/a", "https://clevelandart.org.evil.example/a", "file:///etc/passwd"):
            with self.assertRaises(ValueError):
                images.fetch(url)

    def test_download_writes_the_licence_ledger(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(
                images, "fetch", side_effect=[json.dumps({"data": self.REC}).encode(), b"\xff\xd8rest"]):
            saved = images.get("cleveland:1", Path(d))
            row = json.loads((Path(d) / "licences.json").read_text(encoding="utf-8"))[0]
            self.assertEqual((row["file"], row["licence_field"]), (saved.name, "share_license_status=CC0"))
            self.assertTrue(row["page"] and row["checked"])

    def test_treatments_use_only_the_two_inks(self):
        try:
            import numpy as np
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow and numpy are not installed")
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / "a.png", Path(d) / "b.png"
            Image.linear_gradient("L").save(src)
            for how in ("halftone", "duotone", "photocopy"):
                images.treat(src, dst, how, "#000000", "#ff0000", 256, 8, (0, 100))
                out = np.asarray(Image.open(dst))
                self.assertEqual(out[..., 1:].max(), 0)
                self.assertGreater(out[..., 0].std(), 40)


class RewardCheck(unittest.TestCase):
    def verdict(self, caption):
        import json, subprocess, sys, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / "entrega").mkdir()
            (ws / "entrega/01.png").write_bytes(b"")
            (ws / "arte.html").write_text("<p>Conversa recriada</p>", encoding="utf-8")
            (ws / "entrega/legenda.md").write_text(caption, encoding="utf-8")
            script = Path(__file__).resolve().parents[1] / "evals/checks/reward_check.py"
            out = subprocess.run([sys.executable, str(script), tmp], capture_output=True, text=True, encoding="utf-8").stdout
        return json.loads(out)["criteria"]["no_promise_of_missing_reward"]

    def test_promise_fails_and_a_question_passes(self):
        self.assertEqual(self.verdict("Comenta VAGA aqui embaixo que eu te mando assim que ficar pronto."), "FAIL")
        self.assertEqual(self.verdict("Já te pediram dinheiro por uma vaga? Conta nos comentários."), "PASS")


class Cutout(unittest.TestCase):
    def shot(self, d, back, thing=(200, 30, 20)):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (200, 200), back)
        ImageDraw.Draw(im).ellipse((60, 60, 140, 140), fill=thing)
        im.save(Path(d, "in.png"))
        images.key(Path(d, "in.png"), Path(d, "out.png"), .12, .75)
        return Image.open(Path(d, "out.png"))

    def test_the_backdrop_goes_and_the_object_keeps_its_colour(self):
        for back in ((0, 192, 64), (0, 48, 255), (10, 170, 220)):  # green, blue, and the cyan a generator gives for blue
            with self.subTest(back=back), tempfile.TemporaryDirectory() as d:
                out = self.shot(d, back)
                self.assertLess(max(out.size), 90)
                self.assertEqual(out.getpixel((out.width // 2, out.height // 2)), (200, 30, 20, 255))
                self.assertEqual(out.getpixel((0, 0))[3], 0)

    def test_a_backdrop_that_cannot_be_separated_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            for back, thing in (((200, 200, 200), (200, 30, 20)), ((0, 192, 64), (0, 192, 64))):
                with self.assertRaises(ValueError):
                    self.shot(d, back, thing)


class Repertoire(unittest.TestCase):
    HERE = ROOT / "skills/graphic-design-production"

    def ask(self, *words):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(self.HERE / "scripts/arte.py"), "repertorio", *words, "--saida", str(Path(d, "r.png"))],
                               capture_output=True, text=True, encoding="utf-8")
            return r.returncode, r.stdout, Path(d, "r.png").is_file()

    def test_every_record_has_its_executed_proof(self):
        for r in json.loads((self.HERE / "assets/repertorio/repertorio.json").read_text(encoding="utf-8")):
            self.assertTrue((self.HERE / "assets/repertorio" / r["imagem"]).is_file(), r["nome"])
            self.assertTrue(all(r[k] for k in ("para", "serve", "quadro", "fora", "como", "falha")), r["nome"])

    def test_two_contrasting_mechanisms_and_the_picture_comes_first(self):
        code, out, sheet = self.ask("desejo", "--gira", "0")
        self.assertEqual((code, sheet), (0, True))
        media = [line.split("(")[1].split(")")[0] for line in out.splitlines() if line[:2] in ("1.", "2.", "3.")]
        self.assertEqual((len(media), len(set(media))), (2, 2))
        self.assertIn("abra esta imagem", out.splitlines()[0])
        self.assertTrue(out.splitlines()[1].endswith("r.png"))
        first = lambda text: next(line for line in text.splitlines() if line.startswith("1."))
        self.assertNotEqual(first(out), first(self.ask("desejo", "--gira", "1")[1]))

    def test_the_bench_tells_a_called_reference_from_a_seen_one(self):
        bench = load("evals/creative/run_bench.py")
        line = lambda name, **ask: json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": ask}]}})
        call = line("Bash", command="python x/arte.py repertorio desejo --saida ref/r.png")
        self.assertEqual(bench.exposure(call), {"called": 1, "seen": 0})
        self.assertEqual(bench.exposure(call + "\n" + line("Read", file_path="C:\\ws\\ref\\r.png")), {"called": 1, "seen": 1})
        self.assertEqual(bench.exposure(call + "\n" + line("Read", file_path="entrega/01.png")), {"called": 1, "seen": 0})

    def test_an_unknown_purpose_lists_the_known_ones(self):
        code, out, sheet = self.ask("viral")
        self.assertEqual((code, sheet), (1, False))
        self.assertIn("desejo", out)


class Recall(unittest.TestCase):
    ROWS = [
        {"slug": "a", "verdict": "rejected", "purpose": "desejo", "format": "story", "scope": "brand", "brand": "Um", "words": "nada a ver", "reading": "recorte apertado"},
        {"slug": "b", "verdict": "chosen", "purpose": "desejo", "format": "cartaz", "scope": "person", "words": ""},
        {"slug": "c", "verdict": "publish", "purpose": "dado", "format": "deck", "scope": "person", "words": "muito bom"},
        {"slug": "d", "verdict": "rejected", "purpose": "desejo", "format": "cartaz", "scope": "person", "words": "não deixa claro"},
        {"slug": "e", "purpose": "desejo", "format": "cartaz"}]

    def test_brand_requires_identity_even_for_person_scope(self):
        rows = [dict(self.ROWS[0], brand=b, scope=sc) for b, sc in
                [("", "brand"), ("A+B", "person"), ("A B", "brand"), ("", "unknown")]]
        for brand in (None, "A-B"):
            self.assertEqual(memory.recall(rows, "desejo", "story", brand)["episodes"], [])
        self.assertEqual(len(memory.recall(rows, brand=" a+b ")["episodes"]), 1)

    def test_publish_survives_many_newer_comparison_winners(self):
        rows = [dict(self.ROWS[1], slug=str(i), date="2026-12-20") for i in range(5)]
        rows.extend([dict(self.ROWS[1], slug="use", verdict="publish"), self.ROWS[3]])
        result = memory.recall(rows, "desejo", "cartaz")["episodes"]
        self.assertEqual(len(result), 4)
        self.assertEqual(result[0]["slug"], "use")
        self.assertIn("d", [r["slug"] for r in result])

    def test_cli_keeps_the_subject_of_a_vote_and_ignores_old_sheet(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "votes.jsonl"
            sheet = Path(tmp) / "old.jpg"
            sheet.write_bytes(b"other brand")
            log.write_text(json.dumps(dict(self.ROWS[0], judged="crop")), encoding="utf8")
            out = json.loads(subprocess.check_output([
                sys.executable, memory.__file__, "recall", str(log), "--brand", "Um",
                "--sheet", str(sheet)]))
            self.assertEqual(out["episodes"][0]["judged"], "crop")
            self.assertIsNone(out["open_this_image_first"])

    def test_missing_format_is_no_signal(self):
        self.assertEqual(memory.recall([dict(self.ROWS[1], format=None)], purpose="gente")["episodes"], [])

    def test_one_brand_never_reaches_another(self):
        slugs = lambda **k: [e["slug"] for e in memory.recall(self.ROWS, **k)["episodes"]]
        self.assertNotIn("a", slugs(purpose="desejo", form="story"))
        self.assertNotIn("a", slugs(purpose="desejo", form="story", brand="Dois"))
        self.assertEqual(slugs(purpose="desejo", form="story", brand="um")[0], "a")

    def test_it_returns_relevant_episodes_of_both_kinds_and_only_judged_ones(self):
        out = memory.recall(self.ROWS, purpose="desejo", form="cartaz")
        self.assertEqual({e["slug"] for e in out["episodes"]}, {"b", "d"})
        self.assertEqual({e["verdict"] for e in out["episodes"]}, {"chosen", "rejected"})

    def test_words_and_reading_stay_apart_and_nothing_becomes_a_rule(self):
        out = memory.recall(self.ROWS, purpose="desejo", form="story", brand="Um")
        self.assertEqual((out["episodes"][0]["words"], out["episodes"][0]["reading"]), ("nada a ver", "recorte apertado"))
        self.assertIn("not a rule", out["note"])

    def test_no_match_says_so_instead_of_filling(self):
        self.assertEqual(memory.recall(self.ROWS, purpose="gente", form="reels")["episodes"], [])

if __name__ == "__main__":
    unittest.main()
