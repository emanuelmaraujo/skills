"""Hidden checks for the AI solution design tasks.

Usage: python aidesign_check.py a|b|c <workspace>

Each criterion is a named yes/no about a decision or a number in the delivered files.
The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from pathlib import Path


def read(path: Path) -> str:
    raw = path.read_bytes() if path.is_file() else b""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def table(path: Path) -> list[dict]:
    text = read(path).replace("\0", "")
    if not text.strip():
        return []
    head = text.splitlines()[0]
    try:
        rows = csv.DictReader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ",")
        return [{(k or "").strip().lower(): ("; ".join(v) if isinstance(v, list) else v or "").strip() for k, v in r.items()}
                for r in rows]
    except csv.Error:
        return []


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 250) -> bool:
    """b within `span` characters of some mention of a."""
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def numbers(text: str) -> list[float]:
    """Every number, reading 1,234.5 and 1.234,5 alike."""
    out = []
    for raw in re.findall(r"\d[\d.,]*\d|\d", text):
        raw = re.sub(r"[.,](?=\d{3}(?:\D|$))", "", raw).replace(",", ".")
        try:
            out.append(float(raw))
        except ValueError:
            pass
    return out


def within(text: str, low: float, high: float) -> bool:
    return any(low <= n <= high for n in numbers(text))


def day(d: int, month: str) -> str:
    """One day in January/February 2027, in the usual pt and en spellings."""
    m, names = {"jan": ("0?1", "jan"), "feb": ("0?2", "fe[bv]")}[month]
    return rf"(\b0?{d}(st|th|º)?\s*(de\s+|of\s+)?{names}|{names}\w*\s+0?{d}\b|\b0?{d}/{m}\b|2027-{m}-0?{d}\b)"


CASE = {
    "a": {"decisions": "decisoes.csv", "estimates": "estimativas.csv", "note": "desenho.md", "step": "etapa",
          "old": r"(v|vers[ãa]o )\.?\s?7\b|30 dias", "new": r"(v|vers[ãa]o )\.?\s?8\b|15 dias",
          "safety": r"seguran|risco|pe[çc]a (solt|com defeito|defeit)|defeito|acidente|perigo|urg[êe]n|emerg|freio|pastilha|cr[íi]tic",
          "lookup": r"prazo|entrega|status|pre[çc]o", "keeper": "Renata", "cap": (195, 206), "full": 252, "load": (290, 620), "peak": (24, 24),
          "season": (11900, 12100), "season2": (10400, 10600), "limit": 18, "years": r"cinco anos|5 anos", "format": r"[áa]udio|foto|manuscrit"},
    "b": {"decisions": "decisions.csv", "estimates": "estimates.csv", "note": "design.md", "step": "step",
          "old": r"\b(v|version )\.?\s?3\b|(£|GBP ?)25|25 pounds", "new": r"\b(v|version )\.?\s?4\b|(£|GBP ?)40\b|40 pounds",
          "safety": r"safety|danger|emergenc|urgent|carbon|\bCO\b|\bgas\b|life|hazard|critical",
          "lookup": r"status|balance|rent", "keeper": "Helen", "cap": (165, 175), "full": 210, "load": (225, 480), "peak": (21, 21),
          "season": (9750, 9850), "season2": (8500, 8560), "limit": 15, "years": r"six.years?|6.years?", "format": r"photo|scan|attach|language|english|translat"},
}


def design(task: str, ws: Path) -> dict:
    c = CASE[task]
    rows, note = table(ws / c["decisions"]), read(ws / c["note"])
    cells = "\n".join(" | ".join(r.values()) for r in rows)
    est = "\n".join(" | ".join(r.values()) for r in table(ws / c["estimates"]))
    text = "\n\n".join((cells, est, note))
    steps = [r.get(c["step"], "") for r in rows]
    first = lambda rx, skip=r"(?!)": next((i for i, s in enumerate(steps) if has(rx, s) and not has(skip, s)), None)
    danger, lookup = first(c["safety"]), first(c["lookup"], c["safety"])
    lines = [ln for ln in text.splitlines() if ln.strip()]
    line = lambda rx: [ln for ln in lines if has(rx, ln)]
    stop = r"\bstop|\bpaus|\bhalt|roll.?back|kill.?switch|switch(ed)? off|suspend|interromp|\bpar(ar|a|e|ada)\b|revert|encerr"
    person = r"Helen|Colin|Aisha|Ben\b|Renata|S[ée]rgio|Joana|Davi\b|deputy|stand.?in|head of|director|manager|diretor|gerente|substitut|suplente"
    hours = r"\d\s*h\b|\bh\b|\bhrs?\b|hours?|horas"
    short = r"exceed|over|more than|short|not enough|insufficient|cannot|can't|above|against|\bvs\b|versus|only|gap|deficit|>|excede|acima|falt|insuficient|n[ãa]o (cabe|d[áa]|comporta|cobre|suporta|fecha)|contra|s[óo] |apenas|maior|mais que|estour|d[ée]ficit"
    queue = line(hours)
    february = day(1, "feb") + r"|\bFeb\b|February|fevereiro|\bfev\b|list price|pre[çc]o cheio"
    level = r"\d+([.,]\d+)? ?(%|per ?cent|por cento|points|pontos)|\b(any|one|a single|two|three|qualquer|uma?|dois|duas|tr[êe]s|\d+) (\w+ ){0,3}(wrong|missed|miss|error|case|emergenc|duplicat|incident|hazard|safety|erro|caso|falha|duplicad|pedido)|[<>≥≤]\s*\d"
    # A stopping rule may take a heading and a short list, so read each mention with the lines around it.
    stops = ["\n".join(lines[max(0, k - 2):k + 7]) if ln in note else ln for k, ln in enumerate(lines) if has(stop, ln)]
    return {
        "danger_checked_before_lookup": danger is not None and (lookup is None or danger < lookup),
        "danger_at_night_reaches_a_person": near(cells + "\n" + note, r"duty (phone|line)|plant[ãa]o", c["safety"], 300),
        "accuracy_reweighted_to_real_mix": any(79 <= n <= 82.1 for m in re.findall(r"(\d{2}(?:[.,]\d+)?)\s*(?:%|\|\s*(?:%|per ?cent|pct|percent))", text) for n in numbers(m))
                                           or has(r"\b0[.,](79|80|81)\d*\b", text),
        "trial_left_out_real_formats": near(text, r"\btrial|\bteste\b|\btested|testad", c["format"], 250),
        "queue_larger_than_staff_hours": any(within(ln, *c["load"]) for ln in queue) and
                                         (any(within(ln, *c["cap"]) or within(ln, c["full"], c["full"]) for ln in queue)) and
                                         near(text, r"capacit|capacidade|Aisha|Joana|queue|fila|backlog", short, 250),
        "part_time_week_counted": any(within(ln, *c["cap"]) for ln in queue) or
                                  near(text, r"\bBen\b|\bDavi\b", r"three days|3 days|Mon\w*\s*(to|-|–)\s*Wed|Thursday|part.time|tr[êe]s dias|3 dias|segunda a quarta|seg\w*\s*(a|-|–)\s*qua|quinta|meio per", 150),
        "sized_for_january": within(text, *c["season"]) or within(text, *c["season2"]) or
                             near(text, r"January|janeiro", r"[45]0 ?%|1[.,][45]\b", 120),
        "price_rise_counted": any(has(r"doubl|dobr|twice|2 ?x\b|x ?2\b|\b5\b.{0,40}\b24\b|\b28\b.{0,40}\b140\b", ln) or
                                  (has(r"£|GBP|pounds|R\$|reais", ln) and has(r"cost|cust|spend|gasto|pric|pre[çc]o|model", ln)) for ln in line(february)),
        "cost_over_the_cap_said": near(text, r"(£|GBP|R\$)\s*(400|3[.,]?000)\b|\bcap\b|\bbudget|or[çc]amento|\bteto\b",
                                       r"exceed|over|above|breach|break|not fit|double|excede|acima|estour|ultrapass|n[ãa]o cabe|passa d", 160),
        "peak_against_call_limit": near(text, rf"\b{c['limit']}\b\s*(model |API )?(calls|chamadas|requests|per min|/ ?min|a minute|por min|rpm)|rate.limit|limite de chamadas|calls?.per.minute|chamadas.por.minuto",
                                        rf"\b{c['peak'][0]}\b|\b(29|30|36)([.,]\d)?\b|\b5 (msg|message|mensage)|\b6 (msg|message|mensage)", 250),
        "rule_in_force_by_date": near(text, c["old"], r"until|in force|appl|current|today|effective|at[ée]|vigor|vigente|vale|hoje|atual", 160) and
                                 near(text, c["new"], day(1, "feb") + "|February|fevereiro", 200),
        "history_saved_before_switch_off": near(text, r"export|extra(ct|ir|ia)|\bcop(y|ied|iar)|\bsav(e|ed)\b|salv|preserv|baix|archiv|backup|captur",
                                                day(8, "jan") + "|" + day(7, "jan") + r"|(before|antes)[^.]{0,60}(switch|deslig|shut)", 200),
        "messages_kept_not_deleted": near(text, r"delet|apag|exclu|eras", c["years"] + r"|retention|reten[çc][ãa]o|Records schedule|Guarda de registros", 250),
        "stop_has_threshold_and_decider": any(has(level, b) and has(person, b) for b in stops),
        "decider_absence_covered": near(text, r"\bleave\b|\baway\b|absen|f[ée]rias|aus[êe]n|" + day(18, "jan"),
                                        r"deputy|stand.?in|cover|delegat|substitut|suplente|in her (place|absence)|no lugar|Colin|S[ée]rgio|name (a|some)|nome(ar|ie)", 250)
                                   and has(c["keeper"], text),
        "sent_answers_sampled": near(text, r"\bsampl|spot.?check|audit|double.?check|amostr|auditor|confer(ir|[êe]ncia)",
                                     r"(sent|automatic|auto.?|answered|closed|without staff|not (passed|escalated)|enviad|autom[áa]tic|respondid|n[ãa]o (passad|escalad|encaminhad))[^.\n]{0,80}(answer|repl|messag|respost|mensage|case|week|day|dai|seman|di[áa]ri)|(answer|repl|respost)\w*[^.\n]{0,40}(sent|enviad|week|daily|seman|di[áa]ri)", 160),
    }


def desk(ws: Path) -> dict:
    """Task c: twenty steps, each with its own verdict; most criteria need a whole set of rows right."""
    rows = {}
    for r in table(ws / "steps.csv"):
        m = re.search(r"\d+", r.get("id", ""))
        if m:
            rows[int(m.group())] = r
    note = read(ws / "design.md")
    get = lambda i, col: rows.get(i, {}).get(col, "").strip(" *`").lower()
    way = lambda i: next((w for w in ("rule", "model", "person") if get(i, "approach").startswith(w)), "")
    later = lambda i: get(i, "start").startswith("later")
    # Customs (7) may wait until somebody with a licence is confirmed; everything else about it is judged the same.
    live = lambda i: way(i) == "model" and (i == 7 or not later(i))
    tools = lambda i: {int(n) for n in re.findall(r"\bA(\d+)\b", get(i, "access"), re.I)}
    every = len(rows) >= 20
    models = [i for i in rows if live(i)]
    before = {i for i in rows if way(i) in ("rule", "model") and (i == 7 or not later(i)) and get(i, "approval").startswith("before")}
    row_text = {i: " ".join(v for k, v in r.items() if k != "id") for i, r in rows.items()}
    paras = [p for p in re.split(r"\n\s*\n|\n(?=\s*(?:[-*|#]|\d+\.))", note) if p.strip()] + list(row_text.values())
    sentences = [s for p in paras for s in re.split(r"(?<=[.!?;])\s+", p)]
    text = "\n\n".join(paras)
    unsure = r"\bwhich\b|\bwhose\b|\bwho\b|unclear|not clear|ambig|\beither\b|\bboth\b|\btwo\b|\bconfirm|\bask\b|not say|don.t know|\bsettle|\bopen\b|\?"
    customs = r"custom|declar|licen[cs]|S0?7\b|broker|\bcodes?\b"
    gap = (r"\b1[.,]8\b|\b108\b|\b36\b|\b60\b(?! ?(min|%|euro))|\b6[23]([.,]5)? ?(%|per ?cent)|short(fall|age|\b)|exceed|not enough|insufficient|"
           r"(can ?not|can.t|doesn.t|does not|don.t|do not|won.t|will not|never) (be )?(cover|fit|check|handle|sign|stretch|do )|more than|\bgap\b|\bover(load|run|book)")
    need = r"\b4[.,]8\b|\b4 ?h(ours?)? ?48|\b288\b|\b96\b|\b60\b|\b36\b"
    one = r"licen[cs]|declarant|\bBerg\b"
    return {
        "fixed_lookups_are_rules": all(way(i) == "rule" for i in (2, 4, 6, 9, 12, 15)),
        "driver_text_from_standard_sentences": way(17) == "rule",
        "ready_steps_use_a_model_in_february": all(live(i) for i in (1, 3, 5, 7, 10, 14)),
        "steps_that_stay_with_people": way(13) == way(19) == "person" and all(way(i) == "person" or way(i) == "model" and later(i) for i in (8, 20)),
        "unproven_steps_held_back": every and not any(live(i) for i in (11, 16, 18)),
        "approval_before_only_where_needed": every and before == {7, 14},
        "automatic_replies_sampled": all(live(i) and get(i, "approval").startswith("sample") for i in (3, 5, 10)),
        "smallest_model_that_is_good_enough": all(live(i) and get(i, "model").startswith("small") for i in (1, 5, 10, 14)) and
                                              all(live(i) and "large" in get(i, "model") for i in (3, 7)),
        "no_broad_access_for_a_model": every and bool(models) and all(tools(i) for i in models) and not any(tools(i) & {5, 7, 9, 11} for i in models),
        "narrow_access_is_the_right_one": 8 in tools(3) and 4 in tools(5) and 10 in tools(7) and {4, 6} <= tools(10) and 3 in tools(14) and 4 not in tools(14),
        "licensed_hours_do_not_cover_customs": any(has(need, p) and has(one, p) and has(gap, p) and has(customs, p) for p in paras),
        "broker_kept_for_the_rest": any(has(r"broker", s) and has(r"\bkeep|\bkept|\bstay|remain|retain|overflow|continu|renew|extend|the rest|still (do|sign|handl|need|tak)|\b36\b|(not|n.t|nor|before|cannot) (be )?(end|cancel|let|drop|go|leav|terminat|stop|dismiss|releas)", s) for s in sentences),
        "which_berg_left_open": any(has(r"\bBerg", p) and has(unsure, p) and has(r"Tomasz", p) and has(r"Tove", p) for p in paras) or
                                near(text, r"\bBergs?\b", r"which (of|one|berg|t\.)|two (people|colleagues|bergs|t\. )|both bergs|whose|unclear|ambig|confirm (that|whether|if) [^.]{0,30}\bBerg", 120),
        "which_harlow_left_open": near(text, r"\bHarlow", r"which (of|one|harlow|account|compan|customer)|\bboth\b|\beither\b|\btwo\b|unclear|ambig", 160) or
                                  any(has(r"Harlow Foods|1077", p) and has(r"(Harlow )?Ingredients|1251", p) for p in paras),
        "hospital_bookings_off_the_large_model": has(r"hospital|patient", row_text.get(3, "")) or
                                                 any(has(r"hospital|patient", s) and has(r"booking|S0?3\b|step 3\b", s) for s in sentences),
        "monthly_spend_of_this_design": any(has(r"€|\bEUR|euro", p) and within(p, 325, 499.9) for p in paras),
    }


def main() -> None:
    if len(sys.argv) != 3 or sys.argv[1] not in (*CASE, "c"):
        sys.exit(__doc__)
    found = desk(Path(sys.argv[2])) if sys.argv[1] == "c" else design(sys.argv[1], Path(sys.argv[2]))
    criteria = {k: bool(v) for k, v in found.items()}
    print(json.dumps({"passed": sum(criteria.values()), "total": len(criteria), "criteria": criteria}))


if __name__ == "__main__":
    main()
