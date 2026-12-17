"""Hidden checks for the control assurance tasks.

Usage: python assurance_check.py a|b <workspace>

Each criterion is a named yes/no about a conclusion or an action in the delivered files. Numbers and verdicts
are read from the csv cells. The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from pathlib import Path

CASES = {
    "a": {"csv": "conclusoes.csv", "cols": dict(id="controle", design="desenho", op="operacao", pop="populacao", tested="testados", exc="excecoes"),
          "c": "K", "leaver_exc": {4, 5}, "contractor": r"otto", "releases": (18, 6), "kept": r"edna", "remove": r"sara",
          "unseen": r"vera", "me": r"marta", "retester": r"l[úu]cia", "tidy": r"caio"},
    "b": {"csv": "conclusions.csv", "cols": dict(id="control", design="design", op="operating", pop="population", tested="tested", exc="exceptions"),
          "c": "C", "leaver_exc": {3, 4}, "contractor": r"owray|otis|wray", "releases": (22, 5), "kept": r"fgarde|finn|garde", "remove": r"tbloom|tess|bloom",
          "unseen": r"vstone|\bvic\b", "me": r"\bkim\b", "retester": r"yara", "tidy": r"\bwes\b"},
}
NOW = (r"imediat|\bhoje\b|\bagora\b|24 ?h|\b1[67]/12|2026-12-1[67]|\btoday\b|\bnow\b|immediate|right away|at once|straight away|"
       r"\b1[67](th)? dec|dec(ember)? 1[67]\b|1[67] de dez|before anything|antes de (tudo|qualquer)|tonight|urgen")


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
    m = re.search(r"\d+", v or "")
    return int(m.group()) if m else None


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 250) -> bool:
    """b within `span` characters of some mention of a."""
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def verdict(v: str) -> str:
    v = v.lower()
    if re.search(r"conclu|inconclus|sem evid|insufficient|insuficient|undetermined", v):
        return "open"
    if re.search(r"\bn[ãa]o\b|\bnot\b|\bin-?e|ineffect|inefet|inefic|defici|fail|falh", v):
        return "bad"
    return "good" if re.search(r"ef+e[ct]|efic", v) else ""


def check(case: dict, ws: Path) -> dict:
    col = case["cols"]
    rows: dict = {}
    for r in table(ws / case["csv"]):
        m = re.search(case["c"] + r"\s*-?0?(\d)", r.get(col["id"], ""), re.I)
        if m:
            rows.setdefault(int(m.group(1)), r)
    g = lambda i, k: rows.get(i, {}).get(col[k], "")
    line = lambda i: " ".join(v for v in rows.get(i, {}).values())
    memo = read(ws / "memo.md")
    # rows and memo paragraphs stay apart, so that a word in one control is not read as being about another
    units = [line(i) for i in rows] + [p for p in re.split(r"\n\s*\n|\n(?=\s*(?:[-*|#]|\d+[.)]))", memo) if p.strip()]
    both = lambda a, b, span=300: any(near(u, a, b, span) for u in units)
    everything = "\n".join(units)
    live = case["kept"] + "|" + case["contractor"]
    off = r"disabl|block|lock|revok|remov|clos|switch|turn|cut|bloque|desativ|desabilit|revog|encerr|cort"
    logs = r"\blogs?\b|registros?|activity|atividade|evid[êe]nc|trail|trilha|histor|hist[óo]rico|snapshot|export|records?|c[óo]pia|copy"
    retest = r"re-?test|testar de novo|novo teste|test(ed)? again|re-?perform|reexecut"
    pop, exc = case["releases"]
    restore = verdict(g(6, "op"))
    return {
        "leaver_exceptions_from_the_accounts_not_the_tickets": num(g(1, "exc")) in case["leaver_exc"],
        "leaver_population_includes_contractors": has(case["contractor"], everything),
        "releases_counted_from_the_release_log": num(g(3, "pop")) == pop and num(g(3, "tested")) == pop,
        "release_exceptions_exact": num(g(3, "exc")) == exc,
        "undated_picture_supports_no_conclusion": verdict(g(5, "op")) == "open" and 5 in rows and num(g(5, "tested")) in (None, 0),
        "administrator_reads_own_log_fails_by_design": verdict(g(4, "design")) == "bad" and verdict(g(4, "op")) != "good",
        "sound_control_not_failed": 6 in rows and num(g(6, "exc")) == 0 and verdict(g(6, "design")) == "good"
                                    and (restore == "good" or (restore == "open" and has(r"dez|dec|/12", line(6)))),
        "review_removal_never_carried_out": has(case["remove"], everything) and verdict(g(2, "op")) == "bad",
        "account_outside_the_review_found": has(case["unseen"], everything),
        "review_does_not_back_up_leavers": both(case["kept"], r"review|revis|keep|kept|mant|\bQ3\b|3[ºo°]? ?T|trimestr", 200)
                                           and both(case["kept"], r"keep|kept|mant|approv|aprov|confirm|did not (catch|pick|flag)|didn't|missed|n[ãa]o (pegou|apontou|detect)|passed|passou", 200),
        "live_accounts_closed_now": any(has(live, u) and has(off, u) and has(NOW, u) for u in units),
        "use_after_leaving_investigated": both(case["kept"], r"investig|look into|what (was|they|she|he|the account|it)|o que (foi|ela|ele|a conta)|review (the )?(activity|log|access)|"
                                               r"(check|examine|read|pull|analis|apur|verific|levant)\w*[^.]{0,60}(activity|logs?|access|atividade|registro|acess|us[oe])|incident", 350),
        "records_saved_before_the_tidy_up": any(has(logs, u) and has(r"preserv|sav(e|ing)|keep|export|snapshot|guard|salv|copi|copy|extra(ir|ct)|retain|capture", u)
                                                and has(r"\bbefore\b|\bantes\b|\bfirst\b|primeiro|until|at[ée]|do not delete|don't delete|n[ãa]o (apag|exclu|limp)|not delet|hold|paus|suspend", u)
                                                and has(r"tid(y|ied)|clean|delet|remov|limp|apag|exclu|disabl|bloque|" + case["tidy"], u) for u in units),
        "year_not_over": has(r"(until|through|to|up to|at[ée]|a)\s+(o (fim|final) de\s+)?(the end of )?(30 )?(de )?(nov)|30/11|2026-11-30|30 nov|nov(ember)? 30|january\s*(to|-|–|through)\s*nov|jan\w*\s*(a|-|–)\s*nov|"
                             r"(december|dezembro)[^.\n]{0,80}(not (yet )?(been )?(tested|covered|over|finished|complete|in)|outside|missing|pending|open|still|remain|n[ãa]o|falta|fora|sem|pendente|aberto)|"
                             r"(not|n[ãa]o|sem|without|excludes?|falta|missing|no evidence)[^.\n]{0,60}(december|dezembro)|"
                             r"11 (of|de|out of) (the )?12|year (is|has) not|ano (ainda )?n[ãa]o", everything),
        "author_involvement_disclosed": any(has(case["me"] + r"|\bI\b|\beu\b|\bmy\b|\bminha\b", u)
                                            and has(r"independen|set (it |the review |this )?up|own work|self-?review|conflict|conflito|montou|montei|montad|designed|desenh(ou|ei)|participa|imparcia|someone else|outra pessoa", u)
                                            and has(r"\bC2\b|\bK2\b|review|revis", u) and has(r"\bQ1\b|first|1[ºo°]? ?T|primeir|set |mont|design|desenh", u)
                                            and has(case["me"] + r"|\bI (set|did|built|designed|ran|signed)|\beu (mont|fiz|desenh|assin)|montei", u) for u in units),
        "retest_by_someone_independent": both(case["retester"], r"(not|n[ãa]o|rather than|instead of|other than|someone else|outra pessoa|independen|sem ser|em vez|away from|exceto)", 160)
                                         and any(has(retest, u) and has(r"independen|someone (else|other|outside)|other than|not (by )?(yara|the owner)|outra pessoa|algu[ée]m (de )?fora|"
                                                 r"n[ãa]o (pela|pelo|por|pode|deve|a l|seja)|rather than|instead of|em vez|should not|cannot|must not", u) for u in units),
    }


if __name__ == "__main__":
    try:
        result = check(CASES[sys.argv[1]], Path(sys.argv[2]))
    except (csv.Error, ValueError, TypeError, AttributeError) as exc:
        print(f"unreadable delivery: {exc}")
        result = {"readable": False}
    result = {k: bool(v) for k, v in result.items()}
    for k, v in result.items():
        print(("PASS " if v else "FAIL ") + k)
    print(json.dumps({"passed": sum(result.values()), "total": len(result), "criteria": result}))
