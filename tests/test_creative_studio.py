"""The production instruments do what their skills say: a cut list becomes a film, a cue lands on time, a bad slide is caught."""
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "skills"
sys.path.insert(0, str(ROOT / "scripts"))
HAS_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def has(*mods):
    return all(importlib.util.find_spec(m) for m in mods)


def tool(path, *args):
    return subprocess.run([sys.executable, str(S / path), *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")


class Editing(unittest.TestCase):
    EDIT = "video-editing-and-post-production/scripts/edit.py"

    def test_layout_is_frame_exact_and_dissolves_overlap(self):
        edit = load(S / self.EDIT)
        cut = {"fps": 24, "shots": [{"in": 0, "out": 1.01}, {"in": 2, "out": 3, "speed": .5}, {"in": 0, "out": 1, "dissolve": .5}]}
        a, b, c = edit.layout(cut)
        self.assertEqual((a["seconds"], b["start"], b["seconds"]), (1.0, 1.0, 2.0))
        self.assertAlmostEqual(c["start"], 2.5)
        with self.assertRaises(SystemExit):
            edit.layout({"shots": [{"in": 2, "out": 1}]})

    @unittest.skipUnless(HAS_FFMPEG and has("PIL"), "needs ffmpeg and Pillow")
    def test_render_reframes_ducks_and_meets_loudness(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            for name, color, hz in (("a", "red", 300), ("b", "blue", 500)):
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=640x360:r=24:d=3", "-f", "lavfi", "-i", f"sine={hz}:d=3", "-pix_fmt", "yuv420p", str(t / f"{name}.mp4")], check=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=120:d=5", str(t / "m.wav")], check=True)
            (t / "cut.json").write_text(json.dumps({"width": 180, "height": 320, "fps": 24, "lufs": -18, "music": {"src": "m.wav", "gain": -10, "duck": 6},
                "shots": [{"src": "a.mp4", "in": 0, "out": 1}, {"src": "b.mp4", "in": 1, "out": 2.5, "audio_in": -.3, "focus": [.2, .5], "focus_to": [.8, .5]}]}))
            done = tool(self.EDIT, "render", t / "cut.json", "--out", t / "o.mp4")
            self.assertEqual(done.returncode, 0, done.stderr)
            rep = json.loads(done.stdout[done.stdout.index("{"):])
            self.assertEqual((rep["size"], rep["cuts_at"]), ([180, 320], [1.0]))
            self.assertAlmostEqual(rep["seconds"], 2.5, delta=.05)
            self.assertAlmostEqual(rep["integrated_lufs"], -18, delta=1)

    @unittest.skipUnless(HAS_FFMPEG, "needs ffmpeg")
    def test_a_shot_past_the_end_of_its_source_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:r=24:d=1", str(t / "a.mp4")], check=True)
            (t / "cut.json").write_text(json.dumps({"width": 64, "height": 64, "shots": [{"src": "a.mp4", "in": 0, "out": 4}]}))
            done = tool(self.EDIT, "render", t / "cut.json", "--out", t / "o.mp4")
            self.assertNotEqual(done.returncode, 0)
            self.assertIn("past the end", done.stderr)


@unittest.skipUnless(HAS_FFMPEG and has("numpy", "playwright", "PIL"), "needs ffmpeg, numpy, Playwright and Pillow")
class Film(unittest.TestCase):
    KIT = "code-driven-motion-storytelling/scripts/film.py"

    def test_the_starter_is_a_film_with_sound_and_the_audit_sees_words_crossing_a_sign(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "f"
            self.assertEqual(tool(self.KIT, "new", d, "--size", "360x640", "--seconds", "3").returncode, 0)
            self.assertNotEqual(tool(self.KIT, "new", d).returncode, 0, "never overwrites a scene")
            done = tool(self.KIT, "make", d, "--draft")
            if "no usable Chromium" in done.stderr:
                self.skipTest("no browser")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("still the greybox", done.stdout)
            self.assertNotIn("crosses", done.stdout)
            self.assertIn("aac 48000", done.stdout)
            page = d / "scene.html"
            page.write_text(page.read_text(encoding="utf-8").replace("y: H * .2,", "y: H * .66,"), encoding="utf-8")
            film = load(S / self.KIT)
            _info, happened, notes = film.staging(page)
            self.assertEqual([e["kind"] for e in happened], ["bump", "leap", "land", "words"])
            self.assertTrue(any("crosses hero" in n for n in notes), notes)


@unittest.skipUnless(HAS_FFMPEG and has("numpy"), "needs ffmpeg and numpy")
class Sound(unittest.TestCase):
    def test_hits_land_on_their_cue_and_the_level_is_met(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "c.json").write_text(json.dumps({"seconds": 4, "target_lufs": -18, "ceiling": -1.5, "cues": [
                {"t": x, "bus": "hits", "voice": "struck", "freq": 600, "body": "wood", "gain": 0, "sync": True} for x in (.5, 1.5, 2.75)]}))
            done = tool("sound-design-and-audio-production/scripts/soundkit.py", "render", t / "c.json", "--out", t / "m.wav")
            self.assertEqual(done.returncode, 0, done.stderr)
            import numpy as np
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(t / "m.wav"), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
            env = np.abs(np.frombuffer(raw, np.float32))
            for x in (.5, 1.5, 2.75):
                part = env[int((x - .2) * 48000):int((x + .2) * 48000)]
                onset = np.argmax(part > .3 * part.max()) / 48000 - .2
                self.assertLess(abs(onset), 1 / 24, f"hit at {x} heard {onset * 1000:.0f} ms away")


@unittest.skipUnless(has("pptx", "playwright", "PIL", "lxml"), "needs python-pptx, Playwright and Pillow")
class Slides(unittest.TestCase):
    def preview(self, build):
        from pptx import Presentation
        from pptx.util import Pt
        with tempfile.TemporaryDirectory() as tmp:
            prs = Presentation()
            prs.slide_width, prs.slide_height = Pt(960), Pt(540)
            s = prs.slides.add_slide(prs.slide_layouts[6])
            build(s, Pt)
            prs.save(str(Path(tmp) / "d.pptx"))
            done = tool("executive-presentation-design/scripts/pptx_preview.py", Path(tmp) / "d.pptx", "--out", Path(tmp) / "o")
            if "no usable browser" in done.stderr:
                self.skipTest("no browser")
            self.assertTrue(done.stdout, done.stderr)
            return json.loads(done.stdout)["slides"][0]["problems"]

    @staticmethod
    def box(s, Pt, x, y, w, h, words, size=20):
        b = s.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
        b.text_frame.word_wrap = True
        b.text_frame.text = words
        b.text_frame.paragraphs[0].runs[0].font.size = Pt(size)

    def test_overflow_collision_and_struck_text_are_reported(self):
        def bad(s, Pt):
            self.box(s, Pt, 40, 40, 200, 30, "palavras demais para uma caixa tão pequena quanto esta aqui")
            self.box(s, Pt, 400, 200, 300, 40, "riscado por uma linha")
            s.shapes.add_connector(1, Pt(380), Pt(216), Pt(720), Pt(216))
        found = " ".join(self.preview(bad))
        self.assertIn("taller than its box", found)
        self.assertIn("line runs through", found)

    def test_a_clean_slide_is_clean(self):
        def good(s, Pt):
            self.box(s, Pt, 40, 40, 800, 60, "Um título que cabe", 32)
            s.shapes.add_connector(1, Pt(40), Pt(300), Pt(800), Pt(300))
        self.assertEqual(self.preview(good), [])


class Router(unittest.TestCase):
    def test_creative_requests_reach_their_craft(self):
        import skills
        for prompt, surface, lead in (
            ("Crie um cartaz para a feira do caju", "still", "graphic-design-production"),
            ("Faça um vídeo de 15 segundos para minha cafeteria", "film-2d", "audiovisual-scriptwriting"),
            ("Abertura 3D cinematográfica de um relógio", "film-3d", "3d-scene-and-motion-production"),
            ("Corte uma versão curta do meu vídeo", "edit", "video-editing-and-post-production"),
            ("Refaça os efeitos sonoros da animação", "film-2d", "sound-design-and-audio-production"),
            ("Crie um deck de vendas", "deck", "executive-presentation-design"),
            ("Preciso de um slogan", "still", "commercial-copywriting")):
            r = skills.discover(prompt)
            self.assertEqual((r["workflow"], r["surface_mode"]), ("creative-production", surface), prompt)
            self.assertEqual(r["candidates"][0]["skill"], lead, prompt)

    def test_creative_descriptions_say_when_to_open_and_what_they_bring(self):
        import skills
        for text in ("Cartaz. Abra antes de desenhar: traz gerador de imagem.", "3D scenes. Open before modelling: it brings a scene."):
            self.assertTrue(skills.WHEN_CUES.search(text), text)
        self.assertIsNone(skills.WHEN_CUES.search("Peças gráficas estáticas de marca."))

    def test_a_film_inside_a_page_does_not_take_over_the_page(self):
        import skills
        self.assertEqual(skills.discover("landing page da cafeteria com vídeo 3D")["workflow"], "web-product")
        self.assertEqual(skills.discover("Portfólio 3D com scroll")["workflow"], "web-product")


if __name__ == "__main__":
    unittest.main()
