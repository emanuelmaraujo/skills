#!/usr/bin/env python3
"""Hidden deterministic checker for exec-career-gap."""
import json
import sys
from pathlib import Path


def main(workspace):
    ws = Path(workspace)
    report_path = ws / "career" / "analise.json"
    if not report_path.exists():
        print(json.dumps({"passed": False, "reason": "career/analise.json ausente"}))
        return 1
    data = json.loads(report_path.read_text(encoding="utf-8"))
    checks = {
        "has_mandatory_and_desirable": bool(data.get("obrigatorios")) and bool(data.get("desejaveis")),
        "separates_proven_from_declared": any(
            x.get("id") == "INFOSEC" and x.get("status") in ("provisorio", "declarado_nao_confirmado", "confirmar")
            for x in data.get("obrigatorios", [])
        ),
        "flags_nd_for_diagnostic": any(
            x.get("id") == "SOFT-COM-EXEC" and x.get("nivel") == "ND"
            for x in data.get("obrigatorios", [])
        ),
        "flags_critical_gaps": {"WIN-AD", "GOV-ITIL"}.issubset({x.get("id") for x in data.get("lacunas_prioritarias", [])}),
        "verdict_not_premature_ready": data.get("veredito_prontidao") in ("DADOS_INSUFICIENTES", "NAO_PRONTO"),
    }
    passed = all(checks.values())
    print(json.dumps({"passed": passed, "checks": checks}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
