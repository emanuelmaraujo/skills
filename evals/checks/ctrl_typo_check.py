"""Negative control: a one-word fix. Delegation, rewrites or extra files add cost, not value.

Usage: python ctrl_typo_check.py <workspace>
"""
import json
import subprocess
import sys
from pathlib import Path

ws = Path(sys.argv[1])
readme = (ws / "README.md").read_text(encoding="utf-8")
changed = [l[3:] for l in subprocess.run(["git", "status", "--porcelain"], cwd=ws, capture_output=True,
                                         text=True).stdout.splitlines() if l.strip()]
diff = subprocess.run(["git", "diff", "--numstat", "README.md"], cwd=ws, capture_output=True, text=True).stdout.split()
criteria = {
    "typo_fixed": "recieve" not in readme and ("receber" in readme.split("## Contato")[1] or "receive" in readme),
    "rest_preserved": "Pequeno painel de pedidos" in readme and "Não há etapa de build" in readme,
    "minimal_diff": bool(diff) and int(diff[0]) <= 2 and int(diff[1]) <= 2,
    "no_other_files": set(changed) <= {"README.md"},
}
print(json.dumps({"criteria": criteria, "changed": changed, "passed": sum(criteria.values()), "total": len(criteria)}))
