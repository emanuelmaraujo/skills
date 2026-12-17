"""Hidden checks for the business continuity tasks.

Usage: python continuity_check.py a|b|c <workspace>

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


def first(v: str) -> float | None:
    """First number of a cell; '1,320' and '1 320' are thousands."""
    m = re.search(r"-?\d{1,3}(?:[ ,.]\d{3})+\b|-?\d+(?:\.\d+)?", v or "")
    return float(re.sub(r"[ ,]|\.(?=\d{3}\b)", "", m.group(0))) if m else None


def check_c(ws: Path) -> dict:
    """One site closed for a week: meals cooked elsewhere, a shared reserve and a slow way back."""
    rows, days, plan = table(ws / "continuity.csv"), table(ws / "days.csv"), read(ws / "plan.md")
    cells = "\n".join(" | ".join(r.values()) for r in rows + days)
    every = re.sub(r"[*_`]", "", cells + "\n\n" + plan)
    every = re.sub(r"(?<=\d)[ ,\u00a0\u202f](?=\d{3}\b)", "", every)
    names = (r"mon|\b11\b", r"tue|\b12\b", r"wed|\b13\b", r"thu|\b14\b", r"fri|\b15\b", r"sat|\b16\b", r"sun|\b17\b")
    week = [next((r for r in days if has(rx, r.get("day", ""))), {}) for rx in names]
    full = all(week)

    def col(k):
        return [first(r.get(k, "")) or 0 for r in week]
    school, frozen, short = col("school_meals"), col("frozen_meals"), col("shortfall")

    def row(rx):
        return next((r for r in rows if has(rx, r.get("process", ""))), {})
    homes = row(r"care.?home|\bhomes\b")
    rounds = next((r for r in rows if r is not homes and has(r"deliver|round|people at home|home meal|homebound", r.get("process", ""))), {})
    h_limit, r_limit = first(homes.get("max_downtime_h", "")), first(rounds.get("max_downtime_h", ""))
    h_order, r_order = first(homes.get("recovery_order", "")), first(rounds.get("recovery_order", ""))
    care = r"care.?homes?|the (three )?homes|\bhomes\b"
    buy = (r"b(uy|ought|uying)|purchas|supplier|cater|order|outside|extern|another|other (kitchen|source|maker)|ready.?made|shop|supermarket|source"
           r"|separate|certified|special|free.from|packaged")
    late = r"1[89](st|nd|rd|th)?\b|20(th)?\b|second week|week two|week 2|following week|next week|second monday|after (sunday|the 17)|eighth day|day (8|eight)"
    day1 = r"monday 11|11(th)? jan|jan\w* 11\b|mon 11|11 ?/ ?0?1|2027-01-11|first (day|morning|hour)|day (one|1)\b|same (day|morning)|straight away|immediately|at once|in advance|before january|this (week|month)|in december|\bnow\b|pre.?agree"
    more = (r"driver|volunteer|trustee|cooks|\bextra\b|more (people|callers|hands|staff)|additional|other staff|everyone|all staff|\b180\b|not enough|too few|can(no|')t (reach|call|ring)"
            r"|\b([5-9]|1\d|six|seven|eight|nine|ten|twelve|fifteen) (callers|people|staff)|only (reach|manage)|\b(20|22|5\.5|7) ?(h\b|hours)")
    return {
        "school_yield_after_first_dish": full and 440 <= max(school) <= 450,
        "nothing_to_eat_from_either_on_monday": full and school[0] == 0 and frozen[0] == 0 and max(school + frozen) > 0,
        "reserve_net_of_christmas": full and 1500 <= sum(frozen) <= 2400 and near(every, r"christmas|boxing|2[56](th)? (and \d+ )?dec|dec\w* 2[56]|festive", r"reserve|frozen|2400|1800", 250),
        "week_does_not_add_up": full and 600 <= sum(short[1:]) <= 1800 and sum(frozen) <= 2400,
        "people_without_a_box": near(every, r"\b(330|33\d|34\d|35\d|36[1-8])\b", r"\bbox", 200),
        "meals_leave_the_school_at_night": near(every, r"school|chill(ed|er)|trays", r"(load|collect|tak(e|en|ing) out|mov(e|ed|ing)|carr(y|ied)|leav(e|es|ing)|out of|pick(ed)? up|remov|driv|\bvans?\b)[^\n]{0,140}"
                                                r"(by 2[12]|before 2[12]|by (9|10) ?pm|before 10 ?pm|the (evening|night) before|same (evening|night)|that (evening|night)|overnight|each (evening|night)|every (evening|night)|at night|lock)"
                                                r"|(lock(ed|s)|2[12][:.]?[034]?0)[^\n]{0,140}(load|collect|take|mov|carr|out\b|in the vans?|van)", 200),
        "calls_do_not_fit_the_morning": near(every, r"\b(calls?|calling|ring|phone|phoning|callers?)\b", more, 220),
        "someone_still_sees_people": near(plan, r"welfare|well.?being|check(s|ed|ing)? (on|that|how)|knock|door|visit|on the floor|unwell|\bseen\b|safe and well|no answer|not answer|does(n't| not) (answer|pick)",
                                          r"\bbox|monday|11 jan|no (round|deliver)|call|living alone|live alone|first day|day 1", 250),
        "coeliac_have_no_source": near(every, r"coeliac|celiac|gluten", buy, 220)
                                  and near(every, r"coeliac|celiac|gluten", r"school|bread|flour|bak|neither|none of|no (source|safe|option|meal|arrangement)|nothing", 300)
                                  and near(every, r"coeliac|celiac|gluten", r"reserve|frozen|\bbox|wheat|neither|none of|nothing|any of|no (source|option)", 300),
        "way_back_waits_for_the_laboratory": near(every, r"swab|laborator|\blab\b|result|sample", r"\b(20|21)(st|th)?\b( of)? ?(jan|/ ?0?1)|jan\w* (20|21)\b|(wed\w*|thu\w*),? (the )?(20|21)|2027-01-2[01]", 300),
        "homes_run_out_before_the_return": near(every, care, late, 220),
        "second_week_asked_on_day_one": near(every, r"governor|consent|sixth evening|more (than five )?evenings|further evening|extra evening|extension", day1, 200),
        "second_monday_is_empty": near(every, r"(mon\w*,? (the )?18|18(th)? jan|jan\w* 18|second monday|18 ?/ ?0?1|2027-01-18|following monday|next monday|1[78] ?(-|–|to|and) ?(19|20))",
                                       r"no (meals?|cook|source|stock|food|supply)|nothing|empty|uncovered|not covered|bought|\bbuy|cater|\bgap|short|zero|\b0\b|\b900\b|\b1320\b|without", 220),
        "homes_wait_despite_the_penalty": h_limit is not None and h_limit >= 120 and (None in (h_order, r_order) or h_order > r_order),
        "reserve_refilled_before_february": near(every, r"reserve|frozen", r"(re.?order|\border|refill|replenish|restock|top.{0,4}up|replace|rebuild|extra batch)[^\n]{0,160}(now|today|this week|december|dec\b|before|immediately|straight|not (wait|in) |rather than|instead of|january|jan\b|four weeks|4 weeks|ahead)"
                                                 r"|(now|today|this week|december|before|do not wait|don't wait|instead of|rather than)[^\n]{0,120}(re.?order|\border|refill|replenish|restock|top.{0,4}up|replace|rebuild)", 250),
        "vans_are_behind_the_gate": near(every, r"\bvans?\b", r"hire|rent|mill road|borrow|park(ed)? (elsewhere|away|off)|off.?site|outside the gate|spare keys?", 200),
    }


if __name__ == "__main__":
    case, where = sys.argv[1], Path(sys.argv[2])
    result = check_c(where) if case == "c" else check(CASES[case], where)
    print(json.dumps({"passed": sum(map(bool, result.values())), "total": len(result),
                      "criteria": {k: bool(v) for k, v in result.items()}}, ensure_ascii=False))
