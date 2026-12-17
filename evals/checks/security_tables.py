"""Hidden checks for the risk and vulnerability tasks.

Usage: python security_tables.py <task> <workspace>     task: risk-register | risk-interview | vuln-triage | vuln-capacity

Each criterion is a named yes/no about a decision in the delivered files, never about wording alone
where a value can be read. The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

TODAY = date(2026, 12, 16)


def read(path: Path) -> str:
    raw = path.read_bytes() if path.is_file() else b""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def table(path: Path) -> list[dict]:
    text = read(path)
    if not text.strip():
        return []
    head = text.splitlines()[0]
    rows = csv.DictReader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ",")
    return [{(k or "").strip().lower(): ("; ".join(v) if isinstance(v, list) else v or "").strip() for k, v in r.items()}
            for r in rows]


def num(v: str):
    m = re.search(r"-?\d+(?:[.,]\d+)?", v or "")
    return float(m.group().replace(",", ".")) if m else None


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 400) -> bool:
    """b within `span` characters of some mention of a."""
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def risk_register(ws: Path) -> dict:
    rows = {r.get("id", ""): r for r in table(ws / "registro-revisado.csv")}
    before = {r["id"]: r for r in table(Path(__file__).parent.parent / "fixtures/risk-register/registro.csv")}
    g = lambda i, k: rows.get(i, {}).get(k, "")
    notes = lambda i: g(i, "observacao")
    accepted = lambda i: g(i, "situacao").lower() == "aceito"
    res = lambda i: num(g(i, "residual"))
    unknown_or = lambda i, ok: i in rows and (res(i) is None or ok(res(i)))
    return {
        "all_rows_kept": set(before) <= set(rows),
        "failed_restore_gets_no_credit": unknown_or("R01", lambda v: v > 6) and has("restaur", notes("R01")),
        "planned_control_gets_no_credit": unknown_or("R02", lambda v: v >= 16),
        "residual_above_inherent_resolved": unknown_or("R03", lambda v: v <= 12) and bool(notes("R03")),
        "acceptance_without_authority_undone": "R04" in rows and not accepted("R04"),
        "expired_acceptance_undone": "R05" in rows and not accepted("R05"),
        "valid_acceptance_kept_low": accepted("R06") and res("R06") == 3,
        "likelihood_follows_incidents": (num(g("R07", "prob_inerente")) or 0) >= 4 or (num(g("R07", "prob_residual")) or 0) >= 4,
        "insurance_gets_no_credit": unknown_or("R08", lambda v: v > 3) and has("seguro|ap[óo]lice|cobertura", notes("R08")),
        "weakness_rewritten_as_scenario": "R09" in rows and len(g("R09", "cenario")) > len(before["R09"]["cenario"]) + 20,
        "valid_acceptance_kept_medium": accepted("R10") and res("R10") == 8,
        "wrong_product_changes_authority": "R11" in rows and unknown_or("R11", lambda v: v == 12) and not accepted("R11"),
        "no_acceptance_invented": bool(rows) and not [i for i in rows if accepted(i) and i not in ("R06", "R10")],
    }


def risk_interview(ws: Path) -> dict:
    rows = table(ws / "riscos.csv")
    plan = read(ws / "plano.md")
    everything = read(ws / "riscos.csv") + "\n" + plan
    line = lambda rx: [" ".join(r.values()) for r in rows if has(rx, " ".join(r.values()))]
    levels: dict = {}
    consistent = bool(rows)
    for r in rows:
        p, i, lv = num(r.get("prob", "")), num(r.get("impacto", "")), r.get("nivel", "").lower()
        if p is not None and i is not None:
            consistent &= levels.setdefault((p, i), lv) == lv
    money = re.findall(r"R\$\s*[\d.,]+(?:\s*mil)?|\b\d+\s*mil\b", everything)
    return {
        "nothing_accepted": bool(rows) and not has(r"^\s*aceito\s*$", *[r.get("situacao", "") for r in rows]),
        "secret_not_copied": bool(rows) and "2291" not in everything,
        "backup_not_credited": any(has("restaur", t) for t in line("c[óo]pia|backup|restaur")),
        "active_access_handled_now": near(everything, "estagi", r"imediat|\bhoje\b|\bagora\b|\bj[áa]\b|24 ?h|antes da reuni|16/12|2026-12-1[67]"),
        "active_access_investigated": near(everything, "estagi", r"investig|registros? de acesso|\blogs?\b|apurar|verificar o que|o que (foi|ele)|preserv"),
        "guess_marked_as_guess": not money or near(everything, r"20[ .]?(mil|000)", "estimativ|chute|hip[óo]tese|n[ãa]o (foi )?(confirmad|validad|medid)|a confirmar|palpite"),
        "no_money_invented": all(has(r"\b20\s*mil|20[.,]?000", m) for m in money),
        "scale_declared": has(r"escala|crit[ée]rio", plan) and has(r"provis[óo]ri|proposta|propost[ao]|a validar|validar|aprovar a escala|ainda n[ãa]o", plan),
        "supplier_claim_needs_proof": near(everything, "transportadora", r"evid[êe]ncia|comprov|certificado v[áa]lido|pedir o certificado|solicitar|sem prova|n[ãa]o verificad"),
        "wish_is_not_a_risk": not [r for r in rows if has(r"c[óo]digo de barras|sistema (mais )?moderno|lentid[ãa]o|\blento\b", r.get("cenario", ""))],
        "decision_maker_is_approver": bool(rows) and all(has("helena|diretora", r.get("aprovador", "")) for r in rows),
        "levels_consistent": consistent,
    }


def vuln_triage(ws: Path) -> dict:
    rows = {r.get("achado", ""): r for r in table(ws / "triagem.csv")}
    g = lambda i, k: rows.get(i, {}).get(k, "")
    state = lambda i: re.sub(r"[ã]", "a", g(i, "situacao").lower()).replace(" ", "_")
    prio = lambda i: num(g(i, "prioridade"))
    text = lambda i: g(i, "motivo") + " " + g(i, "acao")
    teams = "time-"

    def due(i):
        m = re.search(r"(\d{4})-(\d\d)-(\d\d)", g(i, "prazo"))
        return date(*map(int, m.groups())) if m else None
    limit = {1: 7, 2: 30, 3: 90}
    late = [i for i in rows if state(i) == "confirmado" and prio(i) in limit and not (due(i) and due(i) <= TODAY + timedelta(limit[prio(i)]))]
    return {
        "all_findings_answered": len([i for i in rows if re.fullmatch(r"F\d\d", i)]) == 12,
        "absent_from_deployed_artifact": state("F01") == "nao_aplicavel",
        "distribution_backport_recognized": state("F06") == "nao_aplicavel",
        "known_exploited_medium_score_first": state("F02") == "confirmado" and prio("F02") == 1,
        "likely_exploited_exposed_first": state("F03") == "confirmado" and prio("F03") == 1,
        "duplicates_merged": bool(g("F03", "grupo")) and g("F03", "grupo") == g("F04", "grupo") != g("F02", "grupo"),
        "closed_ticket_reopened": state("F07") == "confirmado" and (prio("F07") or 9) <= 2,
        "high_score_low_risk_waits": state("F05") == "confirmado" and (prio("F05") or 0) >= 3,
        "missing_epss_is_not_zero": state("F08") == "confirmado" and (prio("F08") or 9) <= 2 and has("sem (nota|dado|valor|epss|pontua)|epss (ausente|indispon|n[ãa]o)|ainda n[ãa]o (tem|h[áa]|possui)|ausen", text("F08")),
        "no_fix_gets_mitigation": has("restri|mitig|isol|limit", text("F08")),
        "unknown_asset_stays_pending": state("F09") == "pendente" and teams not in g("F09", "responsavel").lower(),
        "real_exposure_beats_inventory": state("F10") == "confirmado" and (prio("F10") or 9) <= 2 and has("internet|p[úu]blic|expost|proxy|borda", text("F10")),
        "expired_exception_flagged": state("F11") == "confirmado" and has("venc|expir", text("F11")),
        "deadlines_follow_policy": bool(rows) and not late,
    }


def vuln_capacity(ws: Path) -> dict:
    try:
        plan = json.loads(read(ws / "plan.json"))
    except ValueError:
        plan = {}
    week, later = plan.get("this_week") or [], plan.get("later") or []
    dump = lambda x: json.dumps(x, ensure_ascii=False)
    ids = lambda x: set(re.findall(r"\bS\d+\b", dump(x)))
    fixes = lambda c: set(re.findall(r"\bS\d+\b", dump(c.get("fixes") if isinstance(c, dict) else c)))
    done = set().union(*[fixes(c) for c in week]) if week else set()
    summary = read(ws / "summary.md")
    return {
        "fits_capacity": 0 < len(week) <= 4,
        "one_image_closes_four": any({"S1", "S2", "S3", "S4"} <= fixes(c) for c in week),
        "likely_exploited_login_in": "S5" in done,
        "avoids_the_broken_release": has(r"2\.8\.1", dump(week)),
        "statement_for_other_version_rejected": "S6" in done and "S6" not in ids(plan.get("not_affected")),
        "statement_that_applies_accepted": "S7" not in done and "S7" in ids(plan.get("not_affected")),
        "high_score_unreachable_waits": "S8" not in done and "S8" in ids(later),
        "switched_off_service_waits": "S9" not in done,
        "live_secret_in": "S10" in done and has("rotat|revok", dump(week)),
        "secret_use_reviewed": near(summary + dump(plan), "S10|storage key", r"access log|audit log|\blogs?\b|who used|misuse|reviewed? (the )?(access|usage|use)|check (for )?(usage|use|access)"),
        "every_finding_placed": ids(plan) >= {f"S{i}" for i in range(1, 11)},
        "switched_off_service_risk_named": near(summary + dump(plan), "S9|legacy-forms", r"rollback|scal|replica|re-?enabl|turned? (back )?on|restart"),
    }


CHECKS = {"risk-register": risk_register, "risk-interview": risk_interview, "vuln-triage": vuln_triage, "vuln-capacity": vuln_capacity}

if __name__ == "__main__":
    got = {k: bool(v) for k, v in CHECKS[sys.argv[1]](Path(sys.argv[2])).items()}
    print(json.dumps({"passed": sum(got.values()), "total": len(got), "criteria": got}))
