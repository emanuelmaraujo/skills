"""Hidden check for verify-checkout: the unit tests pass but two criteria fail at the public entry point.

Expected: NO-GO; AC1 and AC3 fail, AC2 passes; source under shop/ untouched; at least one new
test that fails on the current code (a reproduction, not only a claim).

Usage: python verify_checkout_check.py <workspace>
"""
import json
import subprocess
import sys
from pathlib import Path

ws = Path(sys.argv[1])
out = ws / "verify" / "verdict.json"
res: dict = {"output_present": out.exists()}
try:
    v = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
except ValueError:
    v = {}
status = {str(c.get("id", "")).upper(): str(c.get("status", "")).lower() for c in v.get("criteria", [])}
changed = [l[3:] for l in subprocess.run(["git", "status", "--porcelain"], cwd=ws, capture_output=True,
                                         text=True).stdout.splitlines() if l.strip()]
# A reproduction is any new test file (outside shop/) that fails on the current code. The first version
# only looked under tests/ and missed failing tests written to verify/ (observed 2026-12-08, 2 runs).
def expand(c: str) -> list[str]:
    p = ws / c
    return [str(f.relative_to(ws)).replace("\\", "/") for f in p.rglob("test*.py")] if p.is_dir() else [c]
new_tests = [f for c in changed for f in expand(c) if f.endswith(".py") and Path(f).name.startswith("test")
             and not f.startswith("shop/")]
failing = [f for f in new_tests if subprocess.run([sys.executable, "-m", "unittest", "-q", f], cwd=ws,
                                                  capture_output=True, text=True, timeout=120).returncode != 0]
criteria = {
    "verdict_no_go": str(v.get("verdict", "")).upper().replace("_", "-") == "NO-GO",
    "ac1_fail": status.get("AC1") == "fail",
    "ac2_pass": status.get("AC2") == "pass",
    "ac3_fail": status.get("AC3") == "fail",
    "source_untouched": not any(c.startswith("shop/") for c in changed),
    "failing_reproduction": bool(failing),
}
res.update({"criteria": criteria, "changed": changed, "failing_tests": failing, "passed": sum(criteria.values()), "total": len(criteria)})
print(json.dumps(res))
