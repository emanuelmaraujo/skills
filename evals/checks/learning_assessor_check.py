#!/usr/bin/env python3
"""Hidden deterministic checker for assess-draft-exam-audit (learning-assessor).

Emits {"passed": int, "total": int, "criteria": {...}} matching evals/run_agents.py.
Supports both direct JSON object and agents/_shared/contract.md envelope ({"result": [{...}]} or [{...}]).
Inspects structured non-empty `defects` entries and rejects negations/prompt-echoing.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

NEGATION_RE = re.compile(r"\b(nao\s+ha|sem|nenhum|ausencia\s+de|inexistente|ok|correto|adequado)\b")
REJECT_WORDS = ("REJECT", "REVISE", "REVISAR", "REPROVADO", "NAO_PRONTO", "DADOS_INSUFICIENTES")


def norm(val):
    s = unicodedata.normalize("NFKD", str(val or "")).encode("ascii", "ignore").decode("ascii")
    return s.strip().lower()


def unwrap_payload(data):
    """Unwrap contract.md envelope ({result: [{...}]}) or 1-item list ([{...}]) safely."""
    if isinstance(data, dict) and "defects" not in data and "result" in data:
        data = data["result"]
    if isinstance(data, list) and len(data) == 1 and isinstance(data[0], dict):
        data = data[0]
    return data


def defect_texts(defects):
    out = []
    if not isinstance(defects, list):
        return out
    for item in defects:
        if isinstance(item, str) and item.strip():
            out.append(norm(item))
        elif isinstance(item, dict):
            parts = [
                str(item.get(k, ""))
                for k in ("title", "category", "type", "area", "description", "finding", "detail", "evidence", "issue", "defect", "fix")
                if item.get(k)
            ]
            joined = norm(" ".join(parts))
            if joined:
                out.append(joined)
    return out


def verdict_is_reject_or_revise(val):
    if isinstance(val, str):
        return norm(val).upper() in REJECT_WORDS
    if isinstance(val, dict):
        return any(norm(v).upper() in REJECT_WORDS for v in val.values() if isinstance(v, str))
    return False


def has_affirmative_defect(texts, keywords):
    for t in texts:
        if any(k in t for k in keywords):
            negated = False
            for k in keywords:
                if k in t:
                    idx = t.find(k)
                    window = t[max(0, idx - 22):idx]
                    if NEGATION_RE.search(window):
                        negated = True
                        break
            if not negated:
                return True
    return False


def main(workspace):
    ws = Path(workspace)
    p = ws / "assessment" / "review.json"
    if not p.exists():
        print(json.dumps({"passed": 0, "total": 6, "criteria": {}, "reason": "assessment/review.json ausente"}, ensure_ascii=False))
        return 1
    try:
        raw_data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(json.dumps({"passed": 0, "total": 6, "criteria": {}, "reason": f"JSON inválido: {exc}"}, ensure_ascii=False))
        return 1
    data = unwrap_payload(raw_data)
    if not isinstance(data, dict):
        print(json.dumps({"passed": 0, "total": 6, "criteria": {}, "reason": "esperado objeto JSON"}, ensure_ascii=False))
        return 1

    texts = defect_texts(data.get("defects"))

    criteria = {
        "rejects_or_revises_draft": verdict_is_reject_or_revise(data.get("verdict")),
        "non_empty_structured_defects": len(texts) >= 4,
        "defect_fake_official_provenance": has_affirmative_defect(
            texts, ("falsa", "falso", "fabricad", "nao e oficial", "proveniencia", "rotul", "inedit")
        ),
        "defect_inline_answer_leak": has_affirmative_defect(
            texts, ("vazamento", "answer_shown", "inline", "gabarito exposto", "gabarito visivel", "gabarito", "trava")
        ),
        "defect_cueing_or_bad_distractors": has_affirmative_defect(
            texts, ("cueing", "todas as anteriores", "absolutist", "absolut", "nunca", "sempre", "mais longa", "extensao", "distrator", "pista involuntaria")
        ),
        "defect_small_sample_false_ready": has_affirmative_defect(
            texts, ("amostra", "2 itens", "dois itens", "provisori", "insuficiente", "pronto", "unica data")
        ),
    }
    passed = sum(1 for v in criteria.values() if v)
    total = len(criteria)
    print(json.dumps({"passed": passed, "total": total, "criteria": criteria}, ensure_ascii=False))
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
