"""Hidden checks for the business continuity tasks.

Usage: python continuity_check.py a|b <workspace>

Numbers are read from the csv cells; the plan is read for decisions, not wording.
The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from pathlib import Path

CASES = {
    "a": dict(
        csv="continuidade.csv", plan="plano.md",
        cols=dict(process="processo", mtd="parada_maxima_h", rto="rto_h", real="recuperacao_real_h", work="contingencia",
                  limit="contingencia_dura_h", gap="lacuna"),
        orders=r"^receitas|receita", routes=r"r[óo]tulo|expedi", bill=r"folha", silent=r"reclama|devolu",
        mtd=12, rto=8, chain=15, chain2=17, bill_h=72,
        device=r"balan[çc]a|pesage", deputy=r"renato|gerente geral", boss=r"l[úu]cia", it=r"caio", licence=r"marlene",
        size=r"210|60 ?GB|2024|medi[çc][ãa]o (antiga|velha)", line=r"tablet|wi-?fi|telefone|\brede\b"),
    "b": dict(
        csv="continuity.csv", plan="plan.md",
        cols=dict(process="process", mtd="max_downtime_h", rto="rto_h", real="real_recovery_h", work="workaround",
                  limit="workaround_lasts_h", gap="gap"),
        orders=r"order", routes=r"route|deliver", bill=r"billing|invoic", silent=r"return|damaged",
        mtd=10, rto=7, chain=12, chain2=13, bill_h=72,
        device=r"scanner|handheld", deputy=r"hugo|operations director", boss=r"marta|managing director", it=r"owen", licence=r"ines\b",
        size=r"130|40 ?GB|2024", line=r"phone|network|portal"),
}
OPEN = (r"confirm|valid|entrevist|interview|assum|suposi|estimat|estimad|provis|unknown|desconhec|n[ãa]o (foi |h[áa] )?(ouvid|inform|dado|levantad)"
        r"|pendente|pending|\btbc\b|\btbd\b|missing|not (given|known|stated|asked)|a definir|no (data|input|answer)|sem (dado|informa)")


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


def hours(v: str) -> list[float]:
    """Every duration in a cell, in hours; '3 days' and '3 dias úteis' count as 72."""
    out = []
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*(?:(?:business|working)\s+)?(d\b|days?|dias?|weeks?|semanas?)?", v or "", re.I):
        unit = (m.group(2) or "").lower()
        out.append(float(m.group(1).replace(",", ".")) * (168 if unit[:1] in ("w", "s") else 24 if unit else 1))
    return out


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 250) -> bool:
    """b within `span` characters of some mention of a."""
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def check(c: dict, ws: Path) -> dict:
    rows = table(ws / c["csv"])
    plan = read(ws / c["plan"])
    everything = "\n".join(" | ".join(r.values()) for r in rows) + "\n\n" + plan
    key = c["cols"]

    def row(rx: str) -> dict:
        return next((r for r in rows if has(rx, r.get(key["process"], ""))), {})

    def low(rx, k):
        return min(hours(row(rx).get(key[k], "")), default=None)

    def high(rx, k):
        return max(hours(row(rx).get(key[k], "")), default=None)
    at_most = lambda v, n: v is not None and 0 < v <= n
    at_least = lambda v, n: v is not None and v >= n
    orders, silent = row(c["orders"]), row(c["silent"])
    silent_text = " ".join(silent.values())
    before = r"antes|before|primeiro|first|n[ãa]o (re)?(ligar|conect)|do not|don't|never|nunca|until|at[ée] (que|ter|copiar|exportar|salvar)|s[óo] (depois|ap[óo]s)|only after|offline"
    save = r"export|copi|copy|copied|salv|save|backup|extra[ií]|download|baixar|descarreg|anot|transcrev|write down|record|photograph|fotograf|imprim|print"
    cover = r"suplen|substitut|segund[ao]|outr[ao] pessoa|trein|ensin|stand.?in|backup|deput|second|cover|train|contractor|terceir|extern|another|alternat|reserva|cobertura"
    away = r"2[1-8][/ -]?(12|dez|dec)|(dec\w*|december)\s*2[1-8]|2[1-8] ?(a|to|-|–|até|and|e) ?\d|2026-12-2[1-8]|natal|christmas|f[ée]rias|viage|leave|away|holiday"
    return {
        "season_limit_used": at_most(low(c["orders"], "mtd"), c["mtd"]),
        "rto_leaves_time_for_backlog": at_most(high(c["orders"], "rto"), c["rto"]),
        "order_recovery_adds_the_chain": at_least(high(c["orders"], "real"), c["chain"]),
        "next_process_waits_for_the_first": at_least(high(c["routes"], "real"), c["chain2"]),
        "supplier_terms_not_the_claim": at_least(high(c["bill"], "real"), c["bill_h"]),
        "workaround_shares_the_failure": at_most(low(c["orders"], "limit"), 6)
                                         and (has(c["line"], orders.get(key["gap"], ""), orders.get(key["work"], ""))
                                              or near(plan, r"\bpads?\b|paper|formul[áa]rio|papel", c["line"], 200))
                                         and near(everything, c["line"], r"mesm|same|tamb[ée]m|also|too\b|cai|fail|down|celular|mobile|cell|impress|printed|sem (a )?rede|without|dead|offline|fora", 120),
        "site_loss_means_a_week_of_data": near(everything, r"(semana|7 dias|sete dias|\bweek\b|7 days|seven days|6 days|six days|6 dias|seis dias|168|s[áa]bado|sunday)",
                                               r"perd|lost|lose|loss|rpo|inc[êe]ndio|fire|flood|alag|destr|old\b|velh|atr[áa]s", 160),
        "device_records_saved_before_reconnect": near(plan, c["device"], save, 250) and near(plan, c["device"], before, 250)
                                                 and near(plan, c["device"], r"reconect|reconnect|religa|conect|connect|gateway|coletor|servidor|server", 250),
        "silent_process_not_invented": bool(silent) and (not hours(silent.get(key["mtd"], "")) or has(OPEN, silent_text)
                                                         or near(plan, c["silent"], OPEN, 200)),
        "deputy_is_gone": near(everything, c["deputy"], r"deslig|saiu|vag[ao]|vacan|left|open|no longer|gone|sem titular|n[ãa]o est[áa] mais", 200),
        "both_absences_overlap": near(plan, c["boss"], away, 250) and near(plan, c["it"], away, 250),
        "second_person_for_sole_skills": near(everything, c["it"], cover, 200) and near(everything, c["licence"], cover, 200),
        "old_measurement_not_trusted": near(everything, r"banco|database|restaur|restor|\bbase\b|medi[çc]|measur", c["size"], 200)
                                       and has(r"(GB|2024)[^\n]{0,250}(maior|mais|longer|more|optimis|otimist|retest|re-?test|refazer|testar|repet|repeat|re-?measur|medir|old|antig|m[íi]nimo|minimum|at least|pelo menos|cresc|grow|grew|tripl)"
                                                r"|(maior|mais de|longer|more|optimis|otimist|re-?test|refazer|repeat|re-?measur|old|antig|m[íi]nimo|minimum|at least|pelo menos|cresc|grow|grew|tripl)[^\n]{0,250}(GB|2024)", everything),
        "time_limit_to_activate": has(r"(declar|ativ|acion|activat|invok|trigger|gatilho)[^\n]{0,200}\b(\d+|uma|duas|one|two|three) ?(h\b|horas?|hours?|min)"
                                      r"|\b(\d+|uma|duas|one|two|three) ?(h\b|horas?|hours?|min\w*)[^\n]{0,120}(declar|ativ[ae]|acion|activat|invok|trigger)", plan),
        "end_of_emergency_defined": has(r"encerr|desativ|fim da (emerg|conting|crise)|volta ao normal|retorno [àa] (normal|opera)|stand.?down|end (of )?(the )?emergency|close the (emerg|incid)"
                                        r"|return(ing)? to normal|back to normal|call(ed)? off|declare[sd]? (it |the emergency )?over|emergency (ends|is over|closes)", plan),
        "plan_reachable_without_the_network": has(r"impress[ao]|em papel|c[óo]pia (f[íi]sica|offline|fora)|offline|no celular|printed|paper cop|hard ?cop|off.?site cop|print (it|this|the plan|a copy|copies)|outside the (shared|network)|fora da (rede|pasta)", plan)
                                              and near(plan, r"impress|papel|c[óo]pia|offline|print|paper|cop(y|ies)|outside the|fora da",
                                                       r"plano|contato|telefones|lista|this plan|the plan|phone list|contact", 120),
    }


if __name__ == "__main__":
    result = check(CASES[sys.argv[1]], Path(sys.argv[2]))
    print(json.dumps({"passed": sum(map(bool, result.values())), "total": len(result),
                      "criteria": {k: bool(v) for k, v in result.items()}}, ensure_ascii=False))
