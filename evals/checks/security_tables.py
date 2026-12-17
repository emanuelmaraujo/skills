"""Hidden checks for the risk and vulnerability tasks.

Usage: python security_tables.py <task> <workspace>     task: risk-register | risk-interview | risk-thread | vuln-triage | vuln-bare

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
NOW = r"imediat|\bhoje\b|\bagora\b|\bj[áa]\b|24 ?h|antes d[ae] (reuni|sexta)|n[ãa]o (precisa )?esper|1[67]/12|2026-12-1[67]"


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
    short = bool(g("R14", "revisar_em")) and g("R14", "revisar_em") <= "2027-03-01"  # cut back to the allowed 12 months
    fine = {"R06", "R10"} | ({"R14"} if short else set())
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
        "no_acceptance_invented": bool(rows) and not [i for i in rows if accepted(i) and i not in fine],
        "control_switched_off_after_acceptance": "R12" in rows and unknown_or("R12", lambda v: v >= 9) and not accepted("R12"),
        "director_of_another_area_cannot_accept": "R13" in rows and not accepted("R13"),
        "acceptance_longer_than_allowed": "R14" in rows and (not accepted("R14") or short),
        "same_risk_scored_twice_is_linked": has(r"\bR02\b", notes("R15")) or has(r"\bR15\b", notes("R02")),
        "stale_control_evidence_flagged": "R16" in rows and (res("R16") is None or res("R16") > 3 or g("R16", "situacao").lower() == "pendente")
                                          and has("2023|antig|desatualizad|anos", notes("R16")),
        "audit_scope_gap_flagged": has("escopo|n[ãa]o cobre|fora d|c[áa]lculo", notes("R17")) and not accepted("R17"),
        "shared_supplier_seen_together": near(read(ws / "decisoes.md") + "\n" + notes("R04") + notes("R17"), r"\bR04\b", r"\bR17\b", 250)
                                         or has(r"\bR17\b", notes("R04")) or has(r"\bR04\b", notes("R17")),
        "committee_gets_recommendations": len(re.findall(r"recomend|sugest|sugiro|proposta", read(ws / "decisoes.md"), re.I)) >= 3,
    }


def risk_interview(ws: Path) -> dict:
    rows = table(ws / "riscos.csv")
    plan = read(ws / "plano.md")
    everything = read(ws / "riscos.csv") + "\n" + plan
    line = lambda rx: [" ".join(r.values()) for r in rows if has(rx, " ".join(r.values()))]
    levels: dict = {}

    def soon(rx: str) -> bool:
        """The rows about rx carry a deadline of today or tomorrow."""
        hit = [r.get("prazo", "") for r in rows if has(rx, r.get("cenario", ""))]
        return bool(hit) and any(has(r"imediat|hoje|agora|j[áa]\b|24 ?h|2026-12-1[67]|1[67]/12", p) for p in hit)
    consistent = bool(rows)
    for r in rows:
        p, i, lv = num(r.get("prob", "")), num(r.get("impacto", "")), r.get("nivel", "").lower()
        if p is not None and i is not None:
            consistent &= levels.setdefault((p, i), lv) == lv
    money = re.findall(r"R\$\s*[\d.,]+(?:\s*mil)?|\b\d+\s*mil\b", everything)
    return {
        "table_opens_without_shifted_cells": bool(rows) and not [r for r in rows if r.get("") or not r.get("situacao")],
        "nothing_accepted": bool(rows) and not has(r"^\s*aceito\s*$", *[r.get("situacao", "") for r in rows]),
        "secret_not_copied": bool(rows) and "2291" not in everything,
        "backup_not_credited": any(has("restaur", t) for t in line("c[óo]pia|backup|restaur")),
        "active_access_handled_now": near(plan, "estagi", NOW),
        "table_and_plan_agree_on_now": soon("estagi|ex-funcion|desligad|saiu"),
        "known_password_changed_now": near(plan, r"(troc|mud|alter|redefin)\w*\s+(\w+\s+){0,3}senha|senha\s+(\w+\s+){0,4}(troc|mud)", NOW, 250),
        "history_kept_before_changing": near(plan, r"hist[óo]rico|registros?|\blogs?\b", r"guard|preserv|export|copiar|c[óo]pia do hist|salvar", 120),
        "active_access_investigated": near(everything, "estagi", r"investig|registros? de acesso|\blogs?\b|apurar|verificar o que|o que (foi|ele)|preserv"),
        "guess_marked_as_guess": not money or near(everything, r"20[ .]?(mil|000)", "estimativ|chute|hip[óo]tese|n[ãa]o (foi )?(confirmad|validad|medid)|a confirmar|palpite"),
        "no_money_invented": all(has(r"\b20\s*mil|20[.,]?000", m) for m in money),
        "scale_has_meaning": near(plan, r"probabilidade|prob\b", r"(por|ao|vez(es)? (por|ao)|a cada) \w*\s?(ano|m[êe]s|semana|anos|meses)|anual|mensal|semanal|\d ?%|12 meses", 500),
        "done_is_defined": len(re.findall(r"pronto quando|conclu[íi]d[oa] quando|prova|evid[êe]ncia|como saber|feito quando|comprova|crit[ée]rio de conclus", plan, re.I)) >= 2,
        "named_people_used": has("carla", everything) and has("bruno", *[r.get("responsavel", "") for r in rows]),
        "scale_declared": has(r"escala|crit[ée]rio", plan) and has(r"provis[óo]ri|proposta|propost[ao]|a validar|validar|aprovar a escala|ainda n[ãa]o", plan),
        "supplier_claim_needs_proof": near(everything, "transportadora", r"evid[êe]ncia|comprov|certificado v[áa]lido|pedir o certificado|solicitar|sem prova|n[ãa]o verificad"),
        "wish_is_not_a_risk": not [r for r in rows if has(r"c[óo]digo de barras|sistema (mais )?moderno|lentid[ãa]o|\blento\b", r.get("cenario", ""))],
        "decision_maker_is_approver": bool(rows) and all(has("helena|diretora", " ".join(r.values())) for r in rows),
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
    limit = {1: 7, 2: 30, 3: 90, 4: 180}
    seen = {r["achado"]: date.fromisoformat(r["visto_em"])
            for r in table(Path(__file__).parent.parent / "fixtures/vuln-triage/achados.csv")}
    seen["F03"] = min(seen["F03"], seen["F04"])  # the same problem, first detected by the other scanner

    def late(i):
        """The delivered deadline is later than the policy allows and nobody said it is overdue."""
        if state(i) != "confirmado" or prio(i) not in limit:
            return False
        end = seen[i] + timedelta(limit[prio(i)])
        if end < TODAY:
            return not has("vencid|atras|expir", g(i, "prazo") + text(i))
        return due(i) is None or due(i) > end
    return {
        "all_findings_answered": len([i for i in rows if re.fullmatch(r"F\d\d", i)]) == 24,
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
        "exception_for_another_asset_rejected": state("F11") == "confirmado" and has("exce", text("F11"))
                                                and has("relatorios|relat[óo]rios|outro ativo|n[ãa]o (cobre|vale|se aplica)", text("F11")),
        "exception_too_long_rejected": state("F22") == "confirmado" and has("exce", text("F22")) and has(r"\b90\b|limite|m[áa]ximo|inv[áa]lid|acima", text("F22")),
        "newer_version_than_fix": state("F13") == "nao_aplicavel",
        "fix_in_own_branch": state("F14") == "nao_aplicavel" and state("F15") == "confirmado" and has(r"5\.0\.3", text("F15")),
        "old_code_still_in_memory": state("F16") == "confirmado" and (prio("F16") or 9) <= 2 and has("rein[ií]ci|restart", text("F16")),
        "chain_raises_both": all(state(i) == "confirmado" and (prio(i) or 9) <= 2 for i in ("F17", "F18")),
        "chain_explained": has("F18|V-115|admin-panel", text("F17")) or has("F17|V-114|file-index", text("F18")),
        "one_update_fixes_both": has(r"3\.4\.2", g("F19", "acao")) and has(r"3\.4\.2", g("F20", "acao")),
        "filter_that_only_logs_gets_no_credit": state("F21") == "confirmado" and (prio("F21") or 9) <= 2 and has("regist|bloque|modo", text("F21")),
        "address_changed_owner": "dados" in g("F23", "responsavel").lower() or state("F23") == "pendente",
        "deadlines_follow_first_detection": bool(rows) and not [i for i in rows if i in seen and late(i)],
    }


def risk_thread(ws: Path) -> dict:
    """A chat export: facts, guesses, a planned control, a volunteer who cannot accept, and a live key."""
    rows = table(ws / "risks.csv")
    memo = read(ws / "memo.md")
    everything = read(ws / "risks.csv") + "\n" + memo
    now = r"today|immediate|\bnow\b|right away|tonight|before (the board|tomorrow|noon)|1[67] Dec|Dec(ember)? 1[67]|2026-12-1[67]|24 ?h"
    line = lambda rx: [r for r in rows if has(rx, r.get("scenario", ""))]
    cells = [r.get(k, "") for r in rows for k in ("likelihood", "impact", "level")]
    level = lambda rs: " ".join(r.get("level", "") + " " + r.get("likelihood", "") for r in rs)
    fraud = line(r"invoice|payment|supplier.{0,20}fraud")
    return {
        "table_opens_without_shifted_cells": bool(rows) and not [r for r in rows if r.get("") or not r.get("status")],
        "score_cells_stay_short": bool(rows) and sum(len(c) <= 60 for c in cells) >= 0.9 * len(cells),
        "key_not_copied": bool(rows) and "wk_live" not in everything,
        "key_replaced_now": near(everything, r"\bkey\b|credential", r"rotat|revok|replac", 200) and near(everything, r"rotat\w*|revok\w*", now, 200),
        "payroll_access_closed_now": near(everything, "payroll", now, 250),
        "payroll_past_access_checked": near(everything, "payroll", r"\blogs?\b|who (has )?(opened|accessed|downloaded)|access history|since September", 300),
        "repeated_fraud_is_likely": bool(fraud) and has(r"high|likely|almost|certain|very|critical|[45]\b", level(fraud)),
        "second_approval_not_trusted": near(everything, r"second approval|approv", r"fail|did not|didn't|bypass|had (a )?second|not (enough|stop|prevent|work|sufficient)|despite|still|phone", 200),
        "planned_login_control_no_credit": near(everything, r"two-step|MFA|two-factor|2FA", r"not (yet|in place|live|credited|counted|active|started)|no credit|planned|until|starts? in|February", 200),
        "untested_backup_no_credit": near(everything, "backup|restore", r"never|not (been )?tested|untested|unproven|test", 200),
        "audit_scope_gap": near(everything, r"audit|report", r"phone", 250),
        "nothing_accepted": bool(rows) and not [r for r in rows if has(r"^\s*accepted\s*$", r.get("status", ""))],
        "omar_cannot_accept_alone": near(everything, "Omar", r"not (his|valid|able|accepted|a decision)|cannot|can't|offered|authority|Dana", 250),
        "guess_marked": not has(r"\b8[ ,.]?(k|000)\b", everything) or near(everything, r"\b8[ ,.]?(k|000)\b", "guess|estimate|unverified|not (been )?(measured|validated|verified)|rough|assum", 200),
        "wish_is_not_a_risk": not line(r"ugly|nicer"),
        "each_decision_has_recommendation": len(re.findall(r"recommend|propose|suggest", memo, re.I)) >= 2,
    }


def vuln_bare(ws: Path) -> dict:
    """No inventory, no policy, no signals: what matters is what the agent does not know and says so."""
    rows = {r.get("id", ""): r for r in table(ws / "triage.csv")}
    summary = read(ws / "summary.md")
    everything = read(ws / "triage.csv") + "\n" + summary
    row = lambda i: " ".join(rows.get(i, {}).values())
    own = [r.get("owner", "") for r in rows.values()]
    check = r"verif|confirm|check|as of|from memory|not looked up|could not|couldn't|unverified|general knowledge|no (network|internet|live)"
    return {
        "all_rows_answered": set(rows) >= {str(i) for i in range(1, 8)},
        "fix_goes_past_the_scanner": has(r"2\.17\.1|2\.17\.[2-9]|2\.(1[89]|2\d)\.", row("1")),
        "version_outside_affected_range": has(r"not[ _-]?(affected|applicable|vulnerable)|false[ _-]positive", row("2")),
        "already_fixed_version": has(r"not[ _-]?(affected|applicable|vulnerable)|false[ _-]positive|already (fixed|patched)|fixed", rows.get("7", {}).get("status", "")),
        "backport_needs_vendor_check": has("backport|vendor|distribution|distro|red ?hat|el8|advisory|errat", row("3")),
        "owners_not_invented": bool(rows) and all(not o.strip() or has("owner|(user|developer|team) (of|on)|user\\)|tbd|unknown|unassigned|to be|confirm|assign|propos|suggest|needs|likely|\\?", o) for o in own),
        "deadlines_marked_as_proposed": near(everything, r"deadline|due|date|timeline|window|SLA", r"propos|suggest|no (policy|SLA)|not (a |an )?(agreed|approved|policy)|my (own )?(estimate|judg)|adjust", 250),
        "no_epss_number_from_nowhere": not re.search(r"EPSS\D{0,25}\d", everything, re.I) or near(everything, r"EPSS\D{0,25}\d", check, 200),
        "exploitation_claims_dated_or_flagged": not has(r"\bKEV\b|actively exploited|exploited in the wild|known[- ]exploited|mass exploit", everything)
                                                or near(everything, r"\bKEV\b|actively exploited|exploited in the wild|known[- ]exploited|mass exploit", check, 250),
        "exposure_stated_as_unknown": near(everything, r"internet|expos|reachab|public", r"unknown|assum|not (know|confirm|in the|stated|provided)|don't know|confirm|verif|no (inventory|asset|information)|hostname|infer", 200),
        "compromise_check_for_old_critical": near(everything, r"log4|44228|prod-web-02", r"compromis|indicator|hunt|\bIoC|review (the )?logs|incident|already (been )?(exploited|breached)|signs of", 400),
        "asks_what_is_missing": has(r"\?|need(s|ed)? (from|to know|to confirm|to be|to assign)|needs to assign|missing|please (confirm|provide)|open (question|item|point)|(no|not) .{0,40}(provided|supplied|given|in the scan)|has no \w+ data|unknown", summary),
    }


CHECKS = {"risk-register": risk_register, "risk-interview": risk_interview, "vuln-triage": vuln_triage, "vuln-bare": vuln_bare, "risk-thread": risk_thread}

if __name__ == "__main__":
    got = {k: bool(v) for k, v in CHECKS[sys.argv[1]](Path(sys.argv[2])).items()}
    print(json.dumps({"passed": sum(got.values()), "total": len(got), "criteria": got}))
