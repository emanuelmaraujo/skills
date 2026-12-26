"""The production instruments do what their skills say: a cut list becomes a film, a cue lands on time, a bad slide is caught."""
import importlib.util
import json
import os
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


class Images(unittest.TestCase):
    def test_a_spent_engine_is_named_not_asked_twice_and_the_other_takes_over(self):
        im = load(S / "commercial-image-production/scripts/imagine.py")
        calls = []

        def ask(engine, text, refs, tmp):
            calls.append(engine)
            if engine == "codex":
                return [tmp / "out.png"], "You've hit your usage limit. Visit x or try again at 5:54 PM."
            (tmp / "out.png").write_bytes(b"png")
            return [tmp / "out.png"], "done"
        im.ask = ask
        with tempfile.TemporaryDirectory() as d:
            for n in "ab":
                self.assertTrue(im.shoot({"out": f"{d}/{n}.png", "prompt": "x", "engines": ["codex", "agy"]}))
            log = json.loads(Path(d, "imagens.json").read_text(encoding="utf-8"))
        self.assertEqual(calls, ["codex", "agy", "agy"])
        self.assertIn("5:54", im.LIMIT["codex"])
        self.assertEqual({v["engine"] for v in log.values()}, {"agy"})
        im.ask = lambda *a: ([], "NO IMAGE RESOURCE_EXHAUSTED (code 429): Your quota will reset after 4h28m33s.")
        self.assertFalse(im.shoot({"out": "nada.png", "prompt": "x", "engines": ["agy"]}))
        self.assertIn("4h28m33s", im.LIMIT["agy"])

    def test_the_local_engine_gets_the_bare_direction_and_leaves_references_to_the_others(self):
        im = load(S / "commercial-image-production/scripts/imagine.py")
        seen = []

        def run(cmd, **_):
            seen.append(cmd)
            Path(cmd[cmd.index("-o") + 1]).write_bytes(b"png")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        with tempfile.TemporaryDirectory() as d:
            for f in ("sd-cli.exe", "z-image-turbo-q8.gguf", "qwen3-4b-q6.gguf", "ae.safetensors"):
                Path(d, f).write_bytes(b"x")
            os.environ["IMAGINE_LOCAL"] = d
            try:
                self.assertEqual(im.engines()[-1 if not im.codex() else -2], "local")
                im.subprocess = type("P", (), {"run": staticmethod(run), "TimeoutExpired": subprocess.TimeoutExpired, "DEVNULL": subprocess.DEVNULL})
                self.assertTrue(im.shoot({"out": f"{d}/a.png", "prompt": "um barco", "shape": "landscape", "engines": ["local"]}))
                self.assertEqual(seen[0][seen[0].index("-p") + 1], "um barco")
                self.assertGreater(int(seen[0][seen[0].index("-W") + 1]), int(seen[0][seen[0].index("-H") + 1]))
                Path(d, "ref.png").write_bytes(b"x")
                self.assertFalse(im.shoot({"out": f"{d}/b.png", "prompt": "x", "refs": [f"{d}/ref.png"], "engines": ["local"]}))
                self.assertEqual(len(seen), 1)
            finally:
                del os.environ["IMAGINE_LOCAL"]

    def test_the_paid_engine_runs_only_when_named_sends_the_reference_and_stops_at_its_ceiling(self):
        import base64
        import io
        from unittest import mock
        im = load(S / "commercial-image-production/scripts/imagine.py")
        sent = []

        def reply(request, timeout):
            sent.append(request)
            return io.BytesIO(json.dumps({"steps": [{"type": "model_output", "content": [{"type": "image", "data": base64.b64encode(b"\x89PNGx").decode()}]}]}).encode())
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"GEMINI_API_KEY": "segredo", "IMAGINE_GEMINI_DAY": "1", "IMAGINE_GEMINI_LOG": f"{d}/dias.json"}), \
                mock.patch.object(im.urllib.request, "urlopen", reply):
            self.assertNotIn("gemini", im.engines())
            Path(d, "ref.png").write_bytes(b"foto")
            job = {"out": f"{d}/a.png", "prompt": "mude a luz", "refs": [f"{d}/ref.png"], "shape": "9:16", "engines": ["gemini"]}
            self.assertTrue(im.shoot(job))
            body = json.loads(sent[0].data)
            self.assertEqual(base64.b64decode(body["input"][1]["data"]), b"foto")
            self.assertEqual(body["response_format"]["aspect_ratio"], "9:16")
            self.assertFalse(im.shoot({**job, "out": f"{d}/b.png"}))
            self.assertEqual(len(sent), 1)
            self.assertIn("ceiling", im.LIMIT["gemini"])
            self.assertNotIn("segredo", "".join(f.read_text(encoding="utf-8", errors="replace") for f in Path(d).iterdir()))


class Still(unittest.TestCase):
    ARTE = "graphic-design-production/scripts/arte.py"

    def test_a_new_piece_exports_at_size_and_real_defects_are_named_but_intended_ones_are_not(self):
        with tempfile.TemporaryDirectory() as d:
            made = tool(self.ARTE, "nova", f"{d}/e", "--telas", 2)
            self.assertEqual(made.returncode, 0, made.stderr)
            page = Path(d, "e/arte.html")
            blank = page.read_text(encoding="utf-8")
            self.assertEqual(blank.count("@font-face"), 16)

            def see(one, two=""):
                page.write_text(blank.replace('id="t1">', 'id="t1">' + one).replace('id="t2">', 'id="t2">' + two), encoding="utf-8")
                return tool(self.ARTE, "ver", page, "--saida", f"{d}/s", "--escala", 2)
            good = see('<h1 style="font:90px/1 Bowlby One;padding:60px">Pão às 8h<br>todo dia</h1><p style="font:40px Overpass;padding:60px">Rua 1</p>')
            if "nenhum navegador" in good.stderr:
                self.skipTest("no browser")
            self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
            from PIL import Image
            with Image.open(f"{d}/s/02.png") as im:
                self.assertEqual(im.size, (2160, 2700))
            self.assertTrue(Path(d, "e/folha.png").is_file())
            over = '<p style="position:absolute;top:100px;left:60px;font:80px Overpass"{}>Um</p><p style="position:absolute;top:110px;left:70px;font:80px Overpass">Dois</p>'
            bad = see(over.format("") + '<img src="nada.png">', '<p style="font:16px Overpass">miudinho</p><p style="position:absolute;left:1000px;font:60px Overpass">cortado</p>')
            self.assertEqual(bad.returncode, 1)
            for said in ("tela 1: textos se cruzam", "tela 1: imagem não abriu: nada.png", "tela 2: some no celular", 'tela 2: texto fora da tela: "cortado"'):
                self.assertIn(said, bad.stdout)
            self.assertEqual(see(over.format(" data-ok")).returncode, 0)
            label = '<p{} style="font:30px Overpass;letter-spacing:.2em;text-transform:uppercase;padding:60px">encomendas abertas</p>'
            title = '<h1 style="font:90px/1 Newsreader;padding:60px">Ela escurece.<br><span style="color:#c60">E fica sua.</span></h1>'
            taste = see(label.format(""))
            self.assertEqual((taste.returncode, "? cara de modelo pronto" in taste.stdout), (0, True))
            habit = see(label.format("") + title + '<div style="border-top:2px solid #000;margin:60px"></div><p style="font:40px Overpass">R$ 10 · 40 dias</p>').stdout
            for said in ("rótulo miúdo", "título com um pedaço", "ligados por ponto", "1 fio(s)"):
                self.assertIn(said, habit)
            self.assertEqual(see(label.format(" data-ok")).returncode, 0)  # the brand asked for it
            self.assertIn("palavras no quadro", see('<p style="font:40px Overpass">' + "palavra " * 31 + "</p>").stdout)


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
    def test_strip_preserves_overview_and_brief_contacts(self):
        sample = load(S / self.KIT).sample_indices
        self.assertEqual(sample(3, 24, 24), [0, 1, 2])
        self.assertEqual(sample(13, 24, 4), [0, 4, 8, 12])
        hits = [{"t": t} for t in (6.02, 6.02, 12.95, 14, -1, 99)]
        picks = sample(370, 24, 24, hits)
        self.assertEqual(len(set(picks)), 24)
        self.assertTrue({0, 145, 311, 336, 369} <= set(picks))
        self.assertEqual(len(sample(370, 24, 5, hits)), 5)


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


    def test_render_slice_is_frame_exact_with_one_or_two_workers(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "short"
            self.assertEqual(tool(self.KIT, "new", project, "--size", "360x640", "--seconds", "3").returncode, 0)
            frames = []
            for workers in (1, 2):
                out = project / f"{workers}.mp4"
                result = tool(self.KIT, "render", project / "scene.html", "--from", ".5",
                              "--to", "1", "--fps", "12", "--scale", ".5", "--workers", workers, "--out", out)
                if "no usable Chromium" in result.stderr:
                    self.skipTest("no browser")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)["frames"], 6)
                rgb = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(out),
                                               "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
                self.assertEqual(len(rgb), 6 * 180 * 320 * 3)
                frames.append(rgb)
            self.assertEqual(frames[0], frames[1])

    def test_a_still_has_the_size_the_scale_asks_for_and_the_browsers_own_pixels(self):
        import io
        import numpy as np
        from PIL import Image
        film = load(S / self.KIT)
        scene = ROOT / "docs/examples/creative-studio-v6.1/cabure/scene.html"
        with tempfile.TemporaryDirectory() as d:
            for scale, size in ((.5, (960, 540)), (1, (1920, 1080)), (2, (3840, 2160))):
                stage = film.Stage(scene, scale)
                try:
                    stage.still(4, Path(d) / "a.png")
                    plain = Image.open(io.BytesIO(stage.page.screenshot(type="png"))).convert("RGB")
                    fast = Image.open(Path(d) / "a.png").convert("RGB")
                    self.assertEqual(size, fast.size)
                    self.assertLessEqual(int(np.abs(np.asarray(plain, int) - np.asarray(fast, int)).max()), 1)
                finally:
                    stage.close()


@unittest.skipUnless(HAS_FFMPEG and has("numpy"), "needs ffmpeg and numpy")
class Sound(unittest.TestCase):
    def test_noise_without_notes_and_short_transients(self):
        import numpy as np
        k = load(S / "sound-design-and-audio-production/scripts/soundkit.py")
        noise = np.random.default_rng(9).normal(0, .03, k.SR)
        noise[:9600] = noise[33600:] = 0
        runs = k.broadband_windows(noise)
        self.assertEqual([(r["start_s"], r["end_s"]) for r in runs], [(.2, .7)])
        self.assertEqual(k.broadband_windows(noise[:19200]), [])
        self.assertEqual(k.broadband_windows(np.sin(np.arange(k.SR)*np.pi/6)), [])
        self.assertEqual(k.broadband_windows(np.zeros(k.SR)), [])

    def test_only_declared_gaps_are_allowed(self):
        import numpy as np
        from unittest.mock import patch
        k = load(S / "sound-design-and-audio-production/scripts/soundkit.py")
        x = np.tile(np.sin(np.arange(k.SR)*np.pi/12)[:, None], (1, 2))
        x[:14400] = x[28800:] = 0
        with patch.object(k, "load", return_value=x), patch.object(k, "measure", return_value={}), patch("builtins.print"):
            self.assertEqual(k.check(None, None, -16, None), 1)
            self.assertEqual(k.check(None, None, -16, None, [(0,.3)]), 1)
            self.assertEqual(k.check(None, None, -16, None, [(0,.3),(.6,1)]), 0)
            x[:] = 0
            self.assertEqual(k.check(None, None, -16, None, [(0,1)]), 1)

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


class Deck(unittest.TestCase):
    TOOL = "executive-presentation-design/scripts/deck.py"
    HOME = S / "executive-presentation-design/assets/decks"

    def test_a_deck_that_breaks_its_own_request_is_refused(self):
        page = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>T</title><meta name="pedido" content="max=1; lang=pt-BR; notes=all"></head><body>
        <section><h1 style="position:absolute;left:40px;top:40px;width:600px">O trem para as duas linhas</h1><aside>Fala um.</aside></section>
        <section><h2 style="position:absolute;left:40px;top:40px;width:600px">E a rota nova passa por cima</h2></section></body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "deck.html"
            f.write_text(page, encoding="utf-8")
            done = tool(self.TOOL, "build", f, "--no-look")
            if "no usable browser" in done.stderr:
                self.skipTest("no browser")
            self.assertEqual(done.returncode, 1, done.stdout)
            self.assertIn("2 slides, and the request allows at most 1", done.stderr)
            self.assertIn("notes missing on slide 2", done.stderr)
            self.assertFalse(f.with_suffix(".pptx").exists())
            f.write_text(page.replace("max=1", "max=2").replace("cima</h2>", "cima</h2><aside>Fala dois.</aside>"), encoding="utf-8")
            done = tool(self.TOOL, "build", f, "--no-look")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertTrue(f.with_suffix(".pptx").exists())

    def test_the_wrong_language_is_caught_from_the_words(self):
        deck = load(S / self.TOOL)
        said = lambda t: {"lang": "pt-BR", "slides": [{"items": [{"paras": [{"runs": [{"t": t}]}]}], "notes": "x"}]}
        pt, en = "Duas linhas de ônibus não passam porque o trem para a rua e as crianças chegam mais tarde por uma razão só", "The bus is late because the train is at the crossing and we are asking you for a new route by the river"
        self.assertEqual(deck.broken({"lang": "pt-BR"}, said(pt)), [])
        self.assertIn("reads as en", " ".join(deck.broken({"lang": "pt-BR"}, said(en))))

    def test_a_starter_is_a_structure_and_not_a_look(self):
        deck = load(S / self.TOOL)
        with tempfile.TemporaryDirectory() as tmp:
            done = tool(self.TOOL, "new", Path(tmp) / "d", "--like", "escola", "--max", 5)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("cut 2 before", done.stdout)
            html = (Path(tmp) / "d/deck.html").read_text(encoding="utf-8")
            self.assertEqual(deck.asked(html), {"max": "5", "lang": "pt-BR", "notes": "all", "from": "escola"})
            kept = [x.split(":")[0] for x in deck.borrowed(html, Path(tmp) / "d", "escola")]
            self.assertEqual(kept, ["pictures", "palette", "faces", "sentences", "composition"])
            self.assertEqual(deck.borrowed('<section><h1 style="left:9px;top:9px;width:99px">Outra ideia</h1></section>', Path(tmp) / "d", "escola"), [])

    def test_starters_keep_their_own_request_and_stay_light(self):
        deck = load(S / self.TOOL)
        for page in self.HOME.glob("*/deck.html"):
            html = page.read_text(encoding="utf-8")
            self.assertLessEqual(html.count("<section"), int(deck.asked(html)["max"]), page.parent.name)
        self.assertLess(sum(f.stat().st_size for f in self.HOME.rglob("*") if f.is_file()), 3_000_000)


class Router(unittest.TestCase):
    def test_noise_complaints(self):
        import skills
        sound = "sound-design-and-audio-production"
        for q in ("o áudio tá chiado no Reel", "tirar o chiado da gravação", "remove hiss from this recording"):
            self.assertEqual(skills.discover(q)["candidates"][0]["skill"], sound)
        for q in ("instalar driver de áudio", "somar vendas do Instagram"):
            self.assertNotIn(sound, [c["skill"] for c in skills.discover(q)["candidates"][:1]])

    def test_instagram_operations_and_near_misses(self):
        import skills
        for prompt, first in (
            ("planejar calendário de posts para Instagram", "social-campaign-planning"),
            ("analisar desempenho dos Reels", "social-campaign-planning"),
            ("editar um Reel", "video-editing-and-post-production"),
            ("roteiro de Reel", "audiovisual-scriptwriting"),
            ("Reel com áudio chiado", "sound-design-and-audio-production"),
            ("endpoint POST /reels", "api-contract-design"),
            ("crie um vídeo para o site", "audiovisual-scriptwriting"),
        ):
            result = skills.discover(prompt)
            self.assertEqual(result["candidates"][0]["skill"], first, prompt)
            self.assertFalse(any("social-content-production/" in r for r in result["recommended_references"]))
        self.assertNotEqual(skills.discover("posts de blog")["candidates"][0]["skill"], "social-content-production")

    def test_instagram_intents_and_format_specific_references(self):
        import skills
        for prompt, expected in (
            ("Faça conteúdo para Instagram", []),
            ("posts pro insta", ["social-art-direction"]),
            ("faça um post estático", ["social-art-direction"]),
            ("feed do Instagram", ["social-art-direction"]),
            ("Instagram feed post", ["social-art-direction"]),
            ("Instagram carousel", ["carousel"]),
            ("crie um vídeo para o Instagram", ["reels"]),
            ("faça um vídeo para Reels", ["reels"]),
            ("Reels e posts para Instagram", ["reels", "social-art-direction"]),
            ("Crie publicações para o Instagram", []),
            ("Quero um Reel mostrando a cozinha", ["reels"]),
            ("Crie dois reals da coleção", ["reels"]),
            ("Conteúdos no reals e carrosséis para Instagram", ["reels", "carousel"]),
        ):
            result = skills.discover(prompt)
            self.assertEqual(result["candidates"][0]["skill"], "social-content-production", prompt)
            self.assertEqual(result["recommended_references"],
                             [f"social-content-production/{k}.md" for k in expected], prompt)
        for prompt in ("Implementar login com Instagram", "Does this hold over the reals?"):
            self.assertNotEqual(skills.discover(prompt)["workflow"], "creative-production", prompt)


    def test_technical_homonyms_are_not_campaigns(self):
        import skills
        for prompt in ("write user stories", "copy the config file", "fix the cookie banner component",
                       "make the animation in the CSS 200ms faster", "preciso de ajuda com o player de vídeo"):
            self.assertNotEqual(skills.discover(prompt)["workflow"], "creative-production", prompt)
        for prompt in ("cena 3D interativa em three.js", "cena 3D interativa em R3F"):
            self.assertEqual(skills.discover(prompt)["workflow"], "web-product", prompt)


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

    def test_everyday_words_for_a_story_an_ad_and_a_logo(self):
        import skills
        for prompt, lead in (
            ("Crie um story para uma creperie", "social-content-production"),
            ("Faça 3 stories de lançamento", "social-content-production"),
            ("Quero um reel mostrando a cozinha", "social-content-production"),
            ("crie um anúncio", "graphic-design-production"),
            ("Faça um anúncio para o Instagram da padaria", "social-content-production"),
            ("escreva o texto do anúncio", "commercial-copywriting"),
            ("Faça um anúncio em vídeo", "audiovisual-scriptwriting"),
            ("faça um logo", "logo-design"),
            ("Redesenhe o logotipo da oficina", "logo-design"),
            ("anime o logo", "logo-animation")):
            self.assertEqual(skills.discover(prompt)["candidates"][0]["skill"], lead, prompt)
        for prompt in ("Write a user story for login", "Escreva a user story do login", "analise as métricas dos anúncios",
                       "Faça um relatório com o logo da empresa"):
            found = skills.discover(prompt)
            self.assertNotEqual(found["workflow"], "creative-production", prompt)
            self.assertNotIn("logo-design", [c["skill"] for c in found["candidates"]][:1], prompt)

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
