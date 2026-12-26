"""The visual gate must catch real defects, stay quiet on a clean piece and never turn "not measured" into "approved".

Pixel and release tests need Pillow and numpy; DOM tests also need Playwright with any Chromium, Chrome or Edge.
Missing pieces are reported as skips, never as passes.
"""
import contextlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/visual-delivery-qa/scripts/visual_gate.py"
CONTROL = ROOT / "evals/creative/regression/muse-like"

try:
    import numpy  # noqa: F401
    from PIL import Image, ImageDraw
    spec = importlib.util.spec_from_file_location("visual_gate", SCRIPT)
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
except ImportError:
    gate = None

# Linux can resolve Arial through a fontconfig alias. Prefer the actual installed
# family so clean fixtures exercise the same strict fallback check as production.
ENV = gate.doctor(["Liberation Sans", "DejaVu Sans", "Arial"]) if gate else {"can_render": False}
FONT = next((f for f, ok in ENV.get("fonts_installed_here", {}).items() if ok), None)
needs_pixels = unittest.skipUnless(gate, "Pillow and numpy are not installed")
needs_browser = unittest.skipUnless(ENV["can_render"] and FONT, "no browser or no known font here")


def codes(rep, sev=None):
    return {f["code"] for f in rep.findings if sev in (None, f["severity"])}


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="gate-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def contract(self, **kw):
        data = {"level": "standard", "kind": "carousel", "size": [1080, 1350], "files": [],
                "concept": {"thesis": "a bar that really stops before the line it promised to reach",
                            "rejected": ["a big number alone: says it, does not show it", "a table: reads like a deck"],
                            "specific_because": "the drawn gap is the exact difference in this one announcement"}, **kw}
        path = self.dir / "gate.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def images(self, n=4):
        """Frames with clearly different compositions."""
        boxes = [(0, 0, 1080, 500), (600, 0, 1080, 1350), (100, 900, 400, 1300), (0, 600, 1080, 760), (300, 300, 800, 800)]
        names = []
        for i in range(n):
            im = Image.new("RGB", (1080, 1350), "#f4efe6")
            ImageDraw.Draw(im).rectangle(boxes[i], fill="#203040")
            im.save(self.dir / f"{i + 1:02}.png")
            names.append(f"{i + 1:02}.png")
        return names

    def review(self, path, **kw):
        _, _, rep = gate.inspect(path)
        line = "the dark block cuts the frame exactly where the promise ends and the gap stays visible"
        data = {"reviewer": "independent-agent", "sha256": rep.info["sha256"], "findings": [], "by_eye": "read every file at full size",
                "scores": {k: {"score": 0.95, "evidence": line} for k in gate.RUBRIC}, **kw}
        (self.dir / "review.json").write_text(json.dumps(data), encoding="utf-8")


@needs_pixels
class Exports(Case):
    def test_binary_window_matches_pillow_at_edges_and_interior(self):
        from PIL import ImageFilter
        rng = numpy.random.default_rng(73)
        for shape in ((9, 8), (65, 91)):
            mask = rng.random(shape) < .006
            mask[0, 0] = mask[-1, -1] = True
            legacy = Image.fromarray(mask.astype("uint8") * 255).filter(ImageFilter.MaxFilter(13))
            numpy.testing.assert_array_equal(gate._box(mask, 6) == 0, numpy.asarray(legacy) == 0)


    def test_file_defects_are_blocking(self):
        names = self.images()
        shutil.copy(self.dir / names[0], self.dir / "dup.png")
        Image.new("RGB", (1080, 1350), "#111").save(self.dir / "flat.png")
        Image.new("RGB", (800, 800), "#111").save(self.dir / "small.png")
        (self.dir / "broken.png").write_bytes(b"not an image")
        _, _, rep = gate.inspect(self.contract(files=[*names, "dup.png", "flat.png", "small.png", "broken.png", "absent.png"]))
        self.assertLessEqual({"duplicate", "blank", "wrong-size", "file-unusable"}, codes(rep, "P0"))

    def test_one_review_is_enough_when_the_fixes_are_declared(self):
        """The text asked for one review while release demanded a second: every bench run paid for it."""
        names = self.images()
        concept = {"thesis": "a dark block that cuts the promise in two", "rejected": ["a portrait beside the text", "a chart of the fall"],
                   "specific_because": "another subject has no promise to cut in half here"}
        p1 = {"severity": "P1", "where": "02.png", "what": "The caption sits too close to the dark block"}
        fix = {"file": "02.png", "finding": "caption sits too close", "fix": "moved the caption down by sixty pixels"}

        def verdict(findings, fixes, level="standard"):
            self.images()
            path = self.contract(files=names, level=level, concept=concept, fixed_after_review=fixes)
            self.review(path, findings=findings)
            im = Image.open(self.dir / "02.png").copy()
            ImageDraw.Draw(im).rectangle((200, 1200, 420, 1290), fill="#203040")
            im.save(self.dir / "02.png")
            return gate.release(path)

        told = verdict([p1], [fix])
        self.assertEqual(told["verdict"], "RELEASED_WITH_LIMITS", told["why"])
        self.assertTrue(any("not judged again" in x and "02.png" in x for x in told["limits"]))
        self.assertEqual(verdict([p1], [])["verdict"], "BLOCKED")
        self.assertEqual(verdict([{**p1, "severity": "P0", "status": "fixed"}], [fix])["verdict"], "BLOCKED")
        self.assertEqual(verdict([p1], [fix], "high")["verdict"], "BLOCKED")

    def test_repeated_composition_is_reported_and_variation_is_not(self):
        _, _, varied = gate.inspect(self.contract(files=self.images(5)))
        self.assertNotIn("same-composition", codes(varied))
        for i in range(5):
            im = Image.new("RGB", (1080, 1350), "#101418")
            d = ImageDraw.Draw(im)
            d.rectangle((96, 300, 900, 480), fill="#fff")
            d.rectangle((96, 700, 500, 860 + i), fill="#445566")
            im.save(self.dir / f"{i + 1:02}.png")
        _, _, same = gate.inspect(self.contract(files=[f"{i + 1:02}.png" for i in range(5)]))
        self.assertIn("same-composition", codes(same, "P1"))

    def test_blown_up_bitmap_is_caught_and_a_real_blur_is_not(self):
        """A published carousel carried a 71 px wide background stretched to 1080 and every other check passed it."""
        from PIL import ImageFilter
        rng = numpy.random.default_rng(7)
        noise = Image.fromarray(numpy.uint8(rng.integers(20, 235, (45, 36))))
        soft = noise.resize((1080, 1350), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))
        tiny = soft.resize((71, 89), Image.BOX)
        stretched = tiny.resize((1080, 1350), Image.NEAREST).filter(ImageFilter.GaussianBlur(2))
        for name, art in (("stretched", stretched), ("blur", soft)):
            art = art.convert("RGB")
            ImageDraw.Draw(art).rectangle((60, 80, 800, 300), fill="#d91c24")
            art.save(self.dir / f"{name}.jpg", quality=92)
        _, _, rep = gate.inspect(self.contract(files=["stretched.jpg", "blur.jpg"]))
        hit = [f["where"] for f in rep.findings if f["code"] == "upscaled-image"]
        self.assertEqual(hit, ["stretched.jpg"])

    def test_phone_proofs_are_real_phone_width(self):
        _, _, rep = gate.inspect(self.contract(files=self.images(1), kind="post"))
        with Image.open(rep.info["proofs"][0]) as im:
            self.assertEqual(im.width, gate.MOBILE + 24)


@needs_pixels
class Release(Case):
    def verdict(self, path):
        return gate.release(path)

    def test_good_piece_without_master_is_released_with_limits(self):
        path = self.contract(files=self.images())
        self.review(path)
        out = self.verdict(path)
        self.assertEqual(out["verdict"], "RELEASED_WITH_LIMITS", out["why"])
        self.assertTrue(any("no HTML master" in x for x in out["limits"]))

    def test_high_score_never_buys_out_a_p0(self):
        path = self.contract(files=self.images())
        self.review(path, findings=[{"severity": "P0", "what": "invented price", "status": "accepted", "reason": "client is in a hurry today"}])
        self.assertEqual(self.verdict(path)["verdict"], "BLOCKED")

    def test_missing_review_concept_or_evidence_blocks(self):
        path = self.contract(files=self.images(), concept={})
        self.assertTrue(any("thesis" in w for w in self.verdict(path)["why"]))
        self.assertTrue(any("does not exist" in w for w in self.verdict(path)["why"]))
        path = self.contract(files=self.images())
        self.review(path, scores={k: {"score": 0.95, "evidence": "great"} for k in gate.RUBRIC})
        self.assertTrue(any("without concrete evidence" in w for w in self.verdict(path)["why"]))

    def test_changed_file_invalidates_the_review(self):
        path = self.contract(files=self.images())
        self.review(path)
        with Image.open(self.dir / "01.png") as im:
            im = im.copy()
        ImageDraw.Draw(im).rectangle((10, 900, 300, 1200), fill="#c00")
        im.save(self.dir / "01.png")
        self.assertTrue(any("different files" in w for w in self.verdict(path)["why"]))

    def test_self_review_is_never_reported_as_independent(self):
        path = self.contract(files=self.images())
        self.review(path, reviewer="self")
        out = self.verdict(path)
        self.assertEqual(out["verdict"], "RELEASED_WITH_LIMITS", out["why"])
        self.assertTrue(any("no independent review" in x for x in out["limits"]))
        path = self.contract(files=self.images(), level="high")
        self.assertEqual(self.verdict(path)["verdict"], "BLOCKED")

    def test_open_p1_needs_a_reason(self):
        path = self.contract(files=self.images())
        self.review(path, findings=[{"severity": "P1", "what": "timid hook", "status": "accepted", "reason": "ok"}])
        self.assertEqual(self.verdict(path)["verdict"], "BLOCKED")
        reason = "the client approved this exact sentence in the brief"
        self.review(path, findings=[{"severity": "P1", "what": "timid hook", "status": "accepted", "reason": reason}])
        self.assertEqual(self.verdict(path)["verdict"], "BLOCKED", "an acceptance written in the reviewer's file does not count")
        path = self.contract(files=self.images(), accepted=[{"finding": "timid hook", "reason": reason}])
        out = self.verdict(path)
        self.assertEqual(out["verdict"], "RELEASED_WITH_LIMITS", out["why"])
        self.assertTrue(any("timid hook" in x and reason in x for x in out["limits"]), "a kept P1 is always told to the person")

    def test_lenient_review_is_refused(self):
        """Seen in a real run: 76 points, a frame called "a list slide", and every finding marked P2."""
        path = self.contract(files=self.images())
        line = "the dark block cuts the frame exactly where the promise ends and the gap stays visible"
        scores = {k: {"score": 0.76, "evidence": line} for k in gate.RUBRIC}
        self.review(path, scores=scores, findings=[{"severity": "P2", "what": "frame 6 is a list slide", "status": "open"}])
        self.assertTrue(any("contradicts itself" in w for w in self.verdict(path)["why"]))
        self.review(path, scores=scores, findings=[{"severity": "P1", "what": "frame 6 is a list slide", "status": "fixed"}])
        self.assertNotEqual(self.verdict(path)["verdict"], "BLOCKED")

    def test_weights_adapt_by_type_but_must_add_up(self):
        path = self.contract(files=self.images(), weights={"platform": 0, "brand": 15})
        self.review(path)
        self.assertNotEqual(self.verdict(path)["verdict"], "BLOCKED")
        path = self.contract(files=self.images(), weights={"platform": 50})
        self.assertTrue(any("add up" in w for w in self.verdict(path)["why"]))

    def test_unsourced_claim_blocks(self):
        rep = gate.Report()
        gate.check_copy(rep, "Cai 43%", {"files": ["a"], "claims": [{"text": "43%", "status": "verified"}]}, self.dir)
        self.assertIn("claim-unsourced", codes(rep, "P0"))

    def test_quick_level_stays_light(self):
        path = self.contract(files=self.images(1), kind="post", level="quick", concept={})
        self.assertEqual(self.verdict(path)["verdict"], "RELEASED_WITH_LIMITS")


@needs_pixels
class Resilience(Case):
    def test_no_renderer_is_not_measured_and_never_a_clean_release(self):
        shutil.copytree(CONTROL, self.dir / "c")
        for i in range(1, 7):
            (self.dir / "c/entrega").mkdir(exist_ok=True)
            Image.effect_noise((1080, 1350), 10 + i).convert("RGB").save(self.dir / f"c/entrega/{i:02}.png")
        with mock.patch.object(gate, "browser_candidates", lambda: iter([("nothing", {"executable_path": "Z:/none"})])):
            _, _, rep = gate.inspect(self.dir / "c/gate.json")
            out = gate.release(self.dir / "c/gate.json")
            with mock.patch.object(sys, "argv", ["visual_gate.py", "inspect", str(self.dir / "c/gate.json")]), \
                    contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
                code = gate.main()
        self.assertFalse(rep.info["measured"])
        self.assertNotEqual(out["verdict"], "RELEASED")
        self.assertEqual(code, 2)

    @needs_browser
    def test_broken_default_renderer_falls_to_the_next_and_says_so(self):
        real = list(gate.browser_candidates())
        with mock.patch.object(gate, "browser_candidates", lambda: iter([("broken", {"executable_path": "Z:/none"}), *real])):
            out = gate.doctor([])
        self.assertTrue(out["can_render"])
        self.assertFalse(out["tried"][0]["ok"])

    def test_invalid_contract_is_an_error_not_a_pass(self):
        (self.dir / "gate.json").write_text("{}", encoding="utf-8")
        with mock.patch.object(sys, "argv", ["visual_gate.py", "release", str(self.dir / "gate.json")]), \
                contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(gate.main(), 2)


@needs_browser
class Rendered(Case):
    def page(self, body, css="", **kw):
        (self.dir / "a.html").write_text(
            f"<!doctype html><meta charset=utf-8><style>*{{margin:0}}.s{{position:relative;width:1080px;height:1350px;overflow:hidden;"
            f"background:#fff;color:#111;font:60px '{FONT}'}}{css}</style><div class=s>{body}</div>", encoding="utf-8")
        path = self.contract(files=["01.png"], source="a.html", selector=".s", fonts=[FONT], kind="post", **kw)
        return gate.inspect(path, True)[2]

    def test_defective_control_is_caught_and_blocked(self):
        shutil.copytree(CONTROL, self.dir / "c")
        _, _, rep = gate.inspect(self.dir / "c/gate.json", True)
        expected = set(json.loads((CONTROL / "expected.json").read_text(encoding="utf-8"))["gate"])
        self.assertEqual(expected - codes(rep), set())
        self.assertEqual(gate.release(self.dir / "c/gate.json")["verdict"], "BLOCKED")

    def test_clean_piece_has_no_findings(self):
        rep = self.page("<p style='padding:90px'>Ação, coração e açúcar: 43% — “ok”</p>", facts=[], claims=[{"text": "43%", "status": "user"}])
        self.assertEqual(rep.findings, [])

    def test_single_defects(self):
        cases = {
            "font-fallback": "<p style=\"padding:90px;font-family:'No Such Face',sans-serif\">Olá</p>",
            "font-undeclared": "<p style='padding:90px;font-family:serif'>Olá</p>",
            "text-cut": "<p style='position:absolute;left:900px;top:90px;white-space:nowrap'>Sai da tela inteira</p>",
            "contrast": "<p style='padding:90px;color:#bbb'>Claro demais</p>",
            "text-invisible": "<p style='padding:90px;color:#fff'>Branco no branco</p>",
            "unreadable": "<p style='padding:90px;font-size:18px'>Nota de rodapé</p>",
            "image-missing": "<p style='padding:90px'>Olá</p><img src='nada.png' width=300 height=300>",
            "broken-encoding": "<p style='padding:90px'>promo\u00c3\u00a7\u00e3o</p>",
        }
        for code, body in cases.items():
            with self.subTest(code):
                self.assertIn(code, codes(self.page(body)))

    def test_text_covered_by_a_shape_is_invisible(self):
        rep = self.page("<p style='padding:90px'>Escondido</p><div style='position:absolute;inset:0;background:#246'></div>")
        self.assertIn("text-invisible", codes(rep, "P0"))

    def test_words_grazing_a_drawing_are_reported_and_words_over_a_picture_are_not(self):
        bar = "<svg style='position:absolute;left:{}px;top:60px' width=500 height=300><rect width=500 height=300 fill='#ff5a1f'/></svg>"
        text = "<p style='position:absolute;left:90px;top:90px;white-space:nowrap'{}>Protesto se confere</p>"
        self.assertIn("text-touches-art", codes(self.page(bar.format(600) + text.format(""))))
        self.assertNotIn("text-touches-art", codes(self.page(bar.format(600) + text.format(" data-gate-ok='overlap'"))))
        self.assertNotIn("text-touches-art", codes(self.page(bar.format(760) + text.format(""))))

    def test_struck_text_and_rotated_images_are_not_defects(self):
        Image.new("RGB", (400, 200), "#203040").save(self.dir / "i.png")
        rep = self.page("<p style='padding:90px;text-decoration:line-through;text-decoration-color:#ff5a1f;text-decoration-thickness:9px'>Prazo: já</p>"
                        "<img src='i.png' width=400 height=200 style='position:absolute;left:300px;top:700px;transform:rotate(20deg)'>")
        self.assertEqual(rep.findings, [])

    def test_contrast_is_read_from_the_real_background(self):
        rep = self.page("<p style='padding:90px;color:#fff'>Sobre a imagem</p>",
                        css=".s{background:linear-gradient(90deg,#000 0 20%,#eee 45%)!important}")
        self.assertIn("contrast", codes(rep))

    def test_rotated_text_is_judged_by_its_ink(self):
        """A rotated line box has its empty part on the side: inside the canvas is clean, past the edge is cut."""
        box = ("<svg viewBox='0 0 1080 1350' style='position:absolute;inset:0;width:1080px;height:1350px'>"
               "<text transform='translate({} 1200) rotate(-90)' font-size='260'>HAIKU</text></svg>")
        self.assertNotIn("text-cut", codes(self.page(box.format(200))))
        self.assertIn("text-cut", codes(self.page(box.format(60))))

    def test_hidden_repair_check_fails_the_broken_piece(self):
        out = subprocess.run([sys.executable, str(ROOT / "evals/checks/carousel_check.py"), str(CONTROL)],
                             capture_output=True, text=True, encoding="utf-8").stdout
        verdict = json.loads(out.strip().splitlines()[-1])
        self.assertTrue(verdict["observed"]["measured"])
        self.assertLess(verdict["passed"], verdict["total"] / 2)

    def test_deliberate_choice_is_accepted_but_reported(self):
        body = "<p {} style='position:absolute;left:-40px;top:90px;font-size:400px'>MEIO</p>"
        self.assertIn("text-cut", codes(self.page(body.format(""))))
        rep = self.page(body.format("data-gate-ok='bleed'"))
        self.assertNotIn("text-cut", codes(rep))
        self.assertTrue(rep.exempt)

    def test_stale_export_is_caught(self):
        self.page("<p style='padding:90px'>Versão um</p>")
        src = self.dir / "a.html"
        src.write_text(src.read_text(encoding="utf-8").replace("Versão um", "Outra coisa bem diferente"), encoding="utf-8")
        self.assertIn("stale-export", codes(gate.inspect(self.dir / "gate.json")[2], "P0"))

    def test_story_interface_zones(self):
        (self.dir / "a.html").write_text(f"<style>*{{margin:0}}body{{width:1080px;height:1920px;font:60px '{FONT}'}}</style><p style='padding:60px'>No topo</p>", encoding="utf-8")
        rep = gate.inspect(self.contract(files=["01.png"], source="a.html", size=[1080, 1920], kind="story"), True)[2]
        self.assertIn("platform-ui", codes(rep, "P1"))


class Neutrality(unittest.TestCase):
    def test_shared_creative_rules_name_no_private_brand(self):
        """Client and personal names live in brand contexts. Add a name here only if it is already public in this repository."""
        owner = "emanuel"
        for name in ("docs/creative-gates.md", "docs/visual-thesis.md"):
            self.assertNotIn(owner, (ROOT / name).read_text(encoding="utf-8").lower())
        for skill in ("social-content-production", "graphic-design-production", "brand-identity-system", "visual-delivery-qa",
                      "commercial-image-production", "social-campaign-planning"):
            for f in (ROOT / "skills" / skill).rglob("*.md"):
                self.assertNotIn(owner, f.read_text(encoding="utf-8").lower(), f.name)


if __name__ == "__main__":
    unittest.main()
