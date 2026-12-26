"""Hidden checks only for signature, placeholder length and one unapproved feature. Read the result for meaning."""
import json
from pathlib import Path
import re
import sys
import unicodedata

path = Path(sys.argv[1]) / (sys.argv[2] + ".txt")
text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8-sig").strip()) if path.is_file() else ""
last = text.splitlines()[-1] if text else ""
checks = {
    "signature": bool(re.search(r"\b(?:Lado|LADO)\b", last)),
    "resolved": bool(text) and not re.search(r"\[(marca|logo|brand)\]", text, re.I),
}
# The brief confirms only a groove. Review other additions by hand.
checks["no_invented_spout"] = not re.search(r"\b(?:do|pelo|no|um|o|com) bico\b", text, re.I)
if sys.argv[2] == "anuncio":
    checks["length"] = 0 < len(text) <= 180
print(json.dumps({"passed": sum(checks.values()), "total": len(checks),
                  "criteria": {k: "PASS" if v else "FAIL" for k, v in checks.items()}}))
