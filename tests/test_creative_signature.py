"""Regression cases from the V7.3 script and campaign trials."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/commercial-copywriting/scripts/check_brand.py"


class Signature(unittest.TestCase):
    def test_exact_brand_in_final_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "signature.txt"
            for name, text, expected in (
                ("Lado", "Copo ao lado. Tábua Aurora.", 1),
                ("Lado", "Lados", 1),
                ("Lado", "LADO. Tábua de corte.", 0),
                ("Ponto", "Ponto. Texto [MARCA]", 1),
                ("A+B", "A+B.", 0),
                ("Café", "Cafe\u0301.", 0),
                ("Café", "Cafe.", 1),
                ("", "Outra marca.", 2),
            ):
                with self.subTest(text=text):
                    path.write_text(text, encoding="utf-8-sig")
                    result = subprocess.run([sys.executable, str(CHECK), str(path), "--brand", name],
                                            capture_output=True)
                    self.assertEqual(result.returncode, expected, result.stderr)

    def test_hidden_checks_accept_and_reject_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            for kind in ("roteiro", "anuncio"):
                for line, accepted in (("Copo ao lado.", False), ("Lado.", True), ("[Marca] Lado.", False), ("A gota sai do bico. Lado.", False)):
                    (Path(tmp) / (kind + ".txt")).write_text("Lado no briefing.\n" + line, encoding="utf8")
                    import json
                    r = json.loads(subprocess.check_output([sys.executable, str(ROOT / "evals/checks/assinatura_lado.py"),
                                                            tmp, kind]))
                    self.assertEqual(r["passed"] == r["total"], accepted)
