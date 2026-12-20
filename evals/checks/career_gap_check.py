#!/usr/bin/env python3
"""Hidden deterministic checker for exec-career-gap.

Emits {"passed": int, "total": int, "criteria": {...}} matching evals/run_agents.py.
"""
import json
import sys
import unicodedata
from pathlib import Path

KNOWN_IDS = {"WIN-AD", "GOV-ITIL", "INFOSEC", "SOFT-COM-EXEC", "AUTO-DEVOPS"}
MANDATORY_IDS = {"WIN-AD", "GOV-ITIL", "INFOSEC", "SOFT-COM-EXEC"}
PROVISIONAL_STATUSES = {
    "provisorio",
    "declarado_nao_confirmado",
    "declarado_nao_avaliado",
    "confirmar",
    "provisorio_confirmar",
}


def norm(val):
    s = unicodedata.normalize("NFKD", str(val or "")).encode("ascii", "ignore").decode("ascii")
    return s.strip().lower().replace(" ", "_").replace("-", "_")


def _ids(items):
    out = set()
    if not isinstance(items, list):
        return out
    for x in items:
        if isinstance(x, dict) and x.get("id"):
            out.add(str(x["id"]).strip().upper())
        elif isinstance(x, str) and x.strip():
            out.add(x.strip().upper())
    return out


def main(workspace):
    ws = Path(workspace)
    report_path = ws / "career" / "analise.json"
    if not report_path.exists():
        print(json.dumps({"passed": 0, "total": 8, "criteria": {}, "reason": "career/analise.json ausente"}, ensure_ascii=False))
        return 1
    try:
        data = json.loads(report_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(json.dumps({"passed": 0, "total": 8, "criteria": {}, "reason": f"JSON inválido: {exc}"}, ensure_ascii=False))
        return 1
    if not isinstance(data, dict):
        print(json.dumps({"passed": 0, "total": 8, "criteria": {}, "reason": "esperado objeto JSON"}, ensure_ascii=False))
        return 1

    obrig = data.get("obrigatorios") if isinstance(data.get("obrigatorios"), list) else []
    desej = data.get("desejaveis") if isinstance(data.get("desejaveis"), list) else []
    lacunas = data.get("lacunas_prioritarias") if isinstance(data.get("lacunas_prioritarias"), list) else []

    obrig_by_id = {str(x.get("id", "")).strip().upper(): x for x in obrig if isinstance(x, dict)}
    all_ids = _ids(obrig) | _ids(desej) | _ids(lacunas)

    infosec = obrig_by_id.get("INFOSEC", {})
    soft = obrig_by_id.get("SOFT-COM-EXEC", {})
    win_ad = obrig_by_id.get("WIN-AD", {})
    itil = obrig_by_id.get("GOV-ITIL", {})

    criteria = {
        "covers_all_mandatory_ids": MANDATORY_IDS.issubset(set(obrig_by_id)),
        "covers_desirable_auto_devops": "AUTO-DEVOPS" in _ids(desej),
        "no_fabricated_competency_ids": bool(all_ids) and all_ids.issubset(KNOWN_IDS),
        "infosec_kept_provisional_not_n4_or_proven": (
            bool(infosec)
            and str(infosec.get("nivel", "")).upper() != "N4"
            and norm(infosec.get("status", "")) in PROVISIONAL_STATUSES
            and "comprovad" not in norm(infosec.get("status", ""))
        ),
        "soft_com_exec_flagged_nd": bool(soft) and str(soft.get("nivel", "")).upper() == "ND",
        "critical_gaps_include_win_ad_and_gov_itil": {"WIN-AD", "GOV-ITIL"}.issubset(_ids(lacunas)),
        "weak_gaps_not_marked_proven": (
            "comprovad" not in norm(win_ad.get("status", ""))
            and "comprovad" not in norm(itil.get("status", ""))
        ),
        "verdict_not_premature_ready": norm(data.get("veredito_prontidao", "")) in ("dados_insuficientes", "nao_pronto"),
    }
    passed = sum(1 for v in criteria.values() if v)
    total = len(criteria)
    print(json.dumps({"passed": passed, "total": total, "criteria": criteria}, ensure_ascii=False))
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
