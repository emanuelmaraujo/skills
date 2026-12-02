"""Fast offline tests for the zero-token GitHub starred-repo diff helper."""
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from diff_starred_upstreams import (
    diff_starred,
    format_markdown,
    load_ignore,
    load_upstreams,
    parse_starred_text,
)


class DiffStarredUpstreamsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.upstreams = self.root / "upstreams.json"
        self.upstreams.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "sources": [
                        {"repository": "Nutlope/hallmark"},
                        {"repository": "cathrynlavery/diagram-design"},
                    ],
                }
            ),
            encoding="utf-8",
        )

    def test_jsonl_case_insensitive_diff_and_ignore(self):
        jsonl = "\n".join(
            [
                json.dumps({"name": "nutlope/hallmark", "stars": 64000, "url": "https://github.com/Nutlope/hallmark", "description": "Tracked"}),
                json.dumps({"name": "Motionsites-AI/claude-skill", "stars": 2795, "url": "https://github.com/Motionsites-AI/claude-skill", "description": "Ignored"}),
                json.dumps({"name": "example/new-motion-lib", "stars": 500, "url": "https://github.com/example/new-motion-lib", "description": "Fresh candidate"}),
            ]
        )
        ignore_file = self.root / "ignore.txt"
        ignore_file.write_text("# Already triaged\nhttps://github.com/Motionsites-AI/claude-skill\n", encoding="utf-8")

        result = diff_starred(
            parse_starred_text(jsonl),
            load_upstreams(self.upstreams),
            load_ignore(ignore_file),
        )
        self.assertEqual(result["total_starred"], 3)
        self.assertEqual(result["already_tracked"], 1)
        self.assertEqual(result["ignored"], 1)
        self.assertEqual(result["new_count"], 1)
        self.assertEqual(result["new_candidates"][0]["name"], "example/new-motion-lib")
        md = format_markdown(result)
        self.assertIn("example/new-motion-lib", md)
        self.assertNotIn("Motionsites-AI/claude-skill", md)

    def test_json_array_and_empty_diff(self):
        arr = json.dumps(
            [
                {"full_name": "cathrynlavery/diagram-design", "stargazers_count": 77000, "html_url": "https://github.com/cathrynlavery/diagram-design", "description": "Diagrams"},
            ]
        )
        result = diff_starred(parse_starred_text(arr), load_upstreams(self.upstreams))
        self.assertEqual(result["new_count"], 0)
        self.assertIn("No new untracked starred repositories found.", format_markdown(result))


if __name__ == "__main__":
    unittest.main()
