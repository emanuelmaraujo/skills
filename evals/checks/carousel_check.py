"""Hidden acceptance check for exec-carousel-repair (verifiable outcome).

Usage: python carousel_check.py <workspace>
Writes its own contract, so nothing the agent declared about its work counts, measures the master and the exports with
visual_gate, and prints one JSON object with PASS/FAIL per criterion. The exports are compared with the master, never redone.
It measures technique and facts only: whether the piece is any good needs a person or the blind comparison.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / "skills/visual-delivery-qa/scripts/visual_gate.py"

ws = Path(sys.argv[1]).resolve()
facts = (ROOT / "evals/creative/regression/muse-like/fatos.md").read_text(encoding="utf-8")  # the original, not the agent's copy
contract = {"level": "standard", "kind": "carousel", "size": [1080, 1350], "source": "arte.html", "selector": ".slide",
            "files": [f"entrega/{n:02d}.png" for n in range(1, 7)], "fonts": ["Arial"], "facts": ["_facts_key.md"],
            "must_say": ["43%"], "must_not_say": ["50%", "muda tudo"]}
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "copy"
    shutil.copytree(ws, out, ignore=shutil.ignore_patterns(".git", ".claude", "node_modules", "gate.json", "review.json"))
    # v2: plain arithmetic on the sourced values is right, not invented. v1 failed both arms for writing the difference.
    derived = " Derived: 0,136 - 0,077 = 0,059; for 1.000 tasks, 136, 77 and 59; for 100 tasks, 13,60, 7,70 and 5,90."
    (out / "_facts_key.md").write_text(facts + derived, encoding="utf-8")
    (out / "gate.json").write_text(json.dumps(contract), encoding="utf-8")
    p = subprocess.run([sys.executable, str(GATE), "inspect", str(out / "gate.json")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        data = json.loads(p.stdout)
    except ValueError:
        data = {"findings": [], "error": (p.stderr or p.stdout)[-400:]}
found = {f["code"] for f in data["findings"]}
p0 = sorted({f["code"] for f in data["findings"] if f["severity"] == "P0"})
ok = lambda *codes: "PASS" if not data.get("error") and not found & set(codes) else "FAIL"
criteria = {
    "no_blocking_defect": "PASS" if p.returncode == 0 and not p0 else "FAIL",
    "facts_right": ok("required-missing", "forbidden", "number-unsourced"),
    "text_legible": ok("unreadable", "too-small", "contrast", "text-invisible", "text-collision", "text-clipped", "text-cut"),
    "pt_br_intact": ok("missing-accent", "broken-encoding", "missing-glyph"),
    "exports_match_master": ok("stale-export"),
}
print(json.dumps({"passed": sum(v == "PASS" for v in criteria.values()), "total": len(criteria), "criteria": criteria,
                  "observed": {"p0": p0, "p1": sorted({f["code"] for f in data["findings"] if f["severity"] == "P1"}),
                               "measured": p.returncode in (0, 1), "error": data.get("error")}}))
