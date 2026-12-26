import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import skills


class LocalContext(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.project = self.root / "app"
        self.child = self.project / "src"
        self.child.mkdir(parents=True)
        self.registry = self.root / ".skills-local" / "contexts.json"
        self.registry.parent.mkdir()
        self.lib = {"demo": {}}
        self.rule = {"terms": ["retenção", "loja"], "skill": "demo", "check": "Conferir a janela."}

    def lookup(self, directory, prompt):
        with patch.object(skills, "CODE_ROOT", self.root):
            return skills.local_project_rules(directory, prompt, self.lib)

    def save(self, rules):
        self.registry.write_text(json.dumps({str(self.project): rules}), encoding="utf-8")

    def test_scope_and_boundaries(self):
        self.save([self.rule])
        self.assertEqual(self.lookup(self.child, "RETENCAO?")[0]["skill"], "demo")
        self.assertFalse(self.lookup(self.child, "alojamento"))
        self.assertFalse(self.lookup(self.root, "loja"))
        (self.child / ".git").write_text("gitdir: elsewhere")
        self.assertFalse(self.lookup(self.child, "loja"))

    def test_invalid_and_unknown(self):
        self.assertFalse(self.lookup(self.child, "loja"))
        self.registry.write_text("{")
        self.assertFalse(self.lookup(self.child, "loja"))
        self.save([None, {}, dict(self.rule, skill="agent"), dict(self.rule, terms="loja")])
        self.assertFalse(self.lookup(self.child, "loja"))

    def test_commercial_page_is_not_a_film(self):
        self.assertEqual(skills.discover("Crie uma página comercial")["workflow"], "web-product")
        self.assertEqual(skills.discover("Crie um comercial de TV")["surface_mode"], "film-2d")

    def test_registry_path_is_canonicalized(self):
        alias = self.child / ".."
        self.registry.write_text(json.dumps({str(alias): [self.rule]}), encoding="utf-8")
        self.assertEqual(self.lookup(self.project, "loja")[0]["skill"], "demo")

    def test_limit(self):
        self.save([self.rule, self.rule, self.rule])
        self.assertEqual(len(self.lookup(self.child, "loja")), 2)

    def test_financial_and_campaign_intents(self):
        self.assertEqual(skills.discover("Teste estorno em duas lojas")["tier"], "high-risk")
        result = skills.discover("Quantos pedidos o story trouxe?")
        self.assertEqual(result["candidates"][0]["skill"], "social-campaign-planning")
