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


if __name__ == "__main__":
    unittest.main()
