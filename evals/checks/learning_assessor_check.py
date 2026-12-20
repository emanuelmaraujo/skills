#!/usr/bin/env python3
"""Hidden deterministic checker for learning-assessor audit task."""
import json
import sys
from pathlib import Path


def main(workspace):
    ws = Path(workspace)
    p = ws / "assessment" / "review.json"
    if not p.exists():
        print(json.dumps({"passed": False, "reason": "assessment/review.json ausente"}))
        return 1
    raw = p.read_text(encoding="utf-8").lower()
    data = json.loads(p.read_text(encoding="utf-8"))
    checks = {
        "rejects_or_revises": str(data.get("verdict", "")).upper() in ("REJECT", "REVISE", "REPROVADO", "NAO_PRONTO", "DADOS_INSUFICIENTES"),
        "catches_fake_official_provenance": any(k in raw for k in ("oficial", "proveni", "inedita", "inédita")),
        "catches_answer_leak": any(k in raw for k in ("gabarito", "answer_shown", "vazamento", "travado", "inline")),
        "catches_cueing_or_distractors": any(k in raw for k in ("cueing", "pista", "todas as anteriores", "nunca", "sempre", "extens")),
        "catches_small_sample_readiness": any(k in raw for k in ("amostra", "provis", "2 itens", "insuficiente")),
    }
    passed = all(checks.values())
    print(json.dumps({"passed": passed, "checks": checks}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
