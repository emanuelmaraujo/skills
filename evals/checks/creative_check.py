"""Hidden check for open creative tasks. It never scores aesthetics: that is a blind human review.

Usage: python creative_check.py <workspace> [required CTA text, default "Enviar minha peça"]
Reports only delivery facts: index.html exists, its size, external network references,
and the brief's required CTA text. Renders and the blind board are produced separately.
"""
import json
import re
import sys
from pathlib import Path

ws = Path(sys.argv[1])
cta = sys.argv[2] if len(sys.argv) > 2 else "Enviar minha peça"
page = ws / "index.html"
out = {"task": "creative", "output_present": page.exists()}
if page.exists():
    html = page.read_text(encoding="utf-8", errors="replace")
    ext = sorted(set(re.findall(r"""(?:src|href)\s*=\s*["'](https?://[^"']+)""", html, re.I)
                     + re.findall(r"""url\(\s*["']?(https?://[^)"']+)""", html, re.I)
                     + re.findall(r"""@import\s+["']?(https?://[^"';]+)""", html, re.I)))
    checks = {"self_contained": not ext, "cta_text": cta in html}
    out.update({"bytes": len(html.encode("utf-8")), "external_refs": ext, **checks,
                "passed": sum(checks.values()), "total": len(checks)})
else:
    out.update({"passed": 0, "total": 2})
print(json.dumps(out, ensure_ascii=False))
