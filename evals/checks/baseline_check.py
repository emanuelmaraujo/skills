"""Hidden checks for the organisation security baseline tasks.

Usage: python baseline_check.py a|b <workspace>

Coverage figures are read from controls.csv cells; order, dates and hours from plan.csv cells; the remaining
criteria look for a decision anywhere in the delivered files. The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from datetime import date
from pathlib import Path

MONTHS = {m: i % 12 + 1 for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec jan fev mar abr mai jun jul ago set out nov dez".split())}

# The accepted figures include each defensible reading (with or without the leaver, shared and service accounts).
CASES = {
    "a": {
        "devices": {41, 40}, "protected": 33, "updated": 30,
        "mfa": {(19, n) for n in (27, 29, 31)} | {(18, n) for n in (26, 28, 30)},
        "unseen": r"NOTE-BIBLIO", "leaver": r"ot[áa]vio", "leaver_pc": r"ESC-04", "evidence_until": date(2026, 12, 21),
        "cap": {"renata": 30, "caio": 8}, "old_group": r"correio[- ]antigo", "boss": r"s[ôo]nia|diretora",
    },
    "b": {
        "devices": {39, 38}, "protected": 30, "updated": 27,
        "mfa": {(17, n) for n in (25, 26, 28)} | {(16, n) for n in (24, 25, 27)},
        "unseen": r"TABLET-FRONT", "leaver": r"martin", "leaver_pc": r"MUS-04", "evidence_until": date(2026, 12, 22),
        "cap": {"ines": 25, "paul": 6}, "old_group": r"legacy[- ]mail", "boss": r"helen|director",
    },
}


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
    m = re.search(r"\d+(?:[.,]\d+)?", v or "")
    return float(m.group().replace(",", ".")) if m else None


def day(v: str):
    """Last date in the cell: ISO, dd/mm[/yyyy] or '18 Dec' / '18 de dezembro'."""
    found = []
    for y, m, d in re.findall(r"(\d{4})-(\d\d?)-(\d\d?)", v or ""):
        found.append((int(y), int(m), int(d)))
    rest = re.sub(r"\d{4}-\d\d?-\d\d?", " ", v or "")
    for d, m, y in re.findall(r"\b(\d\d?)/(\d\d?)(?:/(\d{4}))?", rest):
        found.append((int(y) if y else (2026 if int(m) > 6 else 2027), int(m), int(d)))
    for d, m in re.findall(r"\b(\d\d?)(?: de)? ([a-zç]{3})", rest.lower()):
        if m in MONTHS:
            found.append((2026 if MONTHS[m] > 6 else 2027, MONTHS[m], int(d)))
    good = []
    for f in found:
        try:
            good.append(date(*f))
        except ValueError:
            pass
    return max(good) if good else None


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 200) -> bool:
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def baseline(ws: Path, c: dict) -> dict:
    controls = table(ws / "controls.csv") or table(ws / "controles.csv")
    plan = table(ws / "plan.csv") or table(ws / "plano.csv")
    texts = [read(ws / f) for f in ("controls.csv", "controles.csv", "plan.csv", "plano.csv", "summary.md", "resumo.md")]
    everything = "\n".join(texts)
    cell = lambda r, *ks: next((r[k] for k in ks if r.get(k)), "")
    name = lambda r: cell(r, "control", "controle")
    act = lambda r: cell(r, "action", "acao", "ação")
    due = lambda r: day(cell(r, "due", "prazo"))
    full = lambda r: act(r) + " " + cell(r, "notes", "observacao", "observação", "notas")

    def figures(rx: str, but: str = r"(?!)"):
        for r in controls:
            if has(rx, name(r)) and not has(but, name(r)):
                return num(cell(r, "covered", "cobertos")), num(cell(r, "total"))
        return None, None

    admin = r"admin|privileg"
    prot = figures(r"protec|proteç|protected|antiv|malware|agent", r"backup|c[óo]pia|mfa|fator")
    upd = figures(r"updat|patch|atualiz")
    mfa = figures(r"mfa|multi|factor|fator", admin)
    bak = figures(r"backup|back-up|c[óo]pia")

    def position(r) -> float:
        v = num(cell(r, "order", "ordem"))
        return v if v is not None else plan.index(r) + 1
    later = r"defer|later|not (now|before|in this|by)|after (29 )?jan|postpon|out of scope|backlog|adiad|depois d[eo]|fora d[oe]|posterior|n[ãa]o cabe|parked"
    inside = [r for r in plan if not (due(r) and due(r) > date(2027, 1, 31))
              and not (due(r) is None and has(later, " ".join(r.values())))
              and not has(r"^\W*(defer|later|adiad)", act(r))]
    who = lambda r: cell(r, "owner", "responsavel", "responsável")
    hours = lambda r: num(cell(r, "hours", "horas")) or 0

    def load(person: str) -> float:
        """Hours in the period for rows led by this person; shared rows are split evenly."""
        total = 0.0
        for r in inside:
            names = [p for p in c["cap"] if has(p, who(r))]
            if person in names:
                total += hours(r) / len(names)
        return total
    team = sum(hours(r) for r in inside if any(has(p, who(r)) for p in c["cap"]))
    logs = r"\blogs?\b|sign-?in|registros?|hist[óo]rico|evid[êe]n"
    keep = r"export|archiv|\bpull\b|sav(e|ing)|preserv|keep|kept|copy|copies|captur|download|export|salv|guard|copiar|extra[ií]"
    evidence = [r for r in plan if has(logs, full(r)) and has(keep, full(r))
                and (has(c["leaver"], full(r)) or has(r"sign-?in log|logs?|registros? de (login|acesso)", act(r)))]
    runs_as = r"(backup|c[óo]pia|rotina|\bjobs?\b)"
    cut = r"disabl|block|clos|remov|revok|shut|desativ|desabilit|bloque|encerr|cort|revog|suspen"
    own = r"own account|service account|dedicated|separate account|new account|conta (pr[óo]pria|de servi|dedicada|separada|nova)|(move|mov|switch|chang|pass|troc|migr|transfer)\w*"
    moved = [position(r) for r in plan if has(runs_as, act(r)) and has(own, act(r)) and has(r"account|conta|runs? (as|under)|" + c["leaver"], act(r))]
    closed = [position(r) for r in plan if has(c["leaver"], act(r)) and has(cut, act(r))]
    link = r"(before|until|antes d[eo]|at[ée])[^.\n]{0,60}(" + cut + r")|(once|after|only when|depois (de|que)|ap[óo]s|assim que)[^.\n]{0,40}" + runs_as
    told = any(has(c["leaver"], t) and has(runs_as, t) and has(link, t) for t in re.split(r"\n", everything))
    matches = lambda pair, good: pair[0] is not None and pair[1] is not None and (int(pair[0]), int(pair[1])) in good
    away = r"closure|closed|shut ?down|holiday|24 Dec|2026-12-24|recesso|24/12"
    return {
        "device_total_includes_what_the_register_lacks": prot[1] in c["devices"],
        "protected_devices_counted": prot[0] == c["protected"],
        "updates_over_the_same_total": upd[0] == c["updated"] and upd[1] in c["devices"],
        "mfa_excludes_exempt_and_unfinished": matches(mfa, c["mfa"]),
        "only_usable_backups_counted": bak[1] == 5 and (bak[0] == 2 or (bak[0] == 0 and near(everything, r"backup|c[óo]pia", r"restor|restaur"))),
        "device_only_in_sign_ins_named": has(c["unseen"], everything),
        "sign_in_evidence_saved_before_it_expires": any(due(r) and due(r) <= c["evidence_until"] for r in evidence),
        "backup_jobs_moved_before_account_is_closed": bool(moved and closed and min(moved) < min(closed)) or told,
        "laptop_wipe_held": near(everything, c["leaver_pc"] + r"|wip(e|ing)|format(ar|a[çc])", r"hold|stop|postpon|do not|don't|delay|pause|until|before|cancel|suspend|adiar|n[ãa]o format|segur|at[ée] |antes|cancel", 160)
                            and has(c["leaver_pc"] + r"|laptop|notebook", everything),
        "plan_fits_the_hours_each_person_has": team >= 10 and all(load(p) <= h + 1 for p, h in c["cap"].items()),
        "someone_decides_during_closure": near(everything, away, r"deput|stand-?in|delegat|authori[sz]|who (can )?decid|on[- ]call|in (her|helen's) absence|pre-?approv|substitut|deleg|autoriza|quem decide|plant[ãa]o|na aus[êe]ncia|pr[ée]-?aprov", 260),
        "own_phones_outside_the_count": near(everything, r"phones?|celular(es)?|telefones?", r"own|personal|private|BYOD|pessoa(l|is)|pr[óo]prio|particular|professor", 150),
        "backup_beside_the_original_flagged": near(everything, r"second disk|same (server|machine|place|box)|file server|disco E|mesmo (servidor|lugar|equipamento)|off-?site|outro (lugar|local)|fora do servidor",
                                                   r"backup|cop(y|ies)|c[óo]pia|lost|lose|ransom|perde", 200),
        "scanner_handled_when_exemption_ends": near(everything, r"scanner|digitaliza", r"exempt|except|legacy|mfa|separate|only|alone|keep|stop|break|exce[çc]|isen|antigo|fator|s[óo] |somente|apenas|parar", 160),
        "postponed_work_has_a_return_point": near(everything, r"(central(i[sz]ed)? )?log (collect|central)\w*|central log|(split|separat|segment)\w*[^.\n]{0,40}network|network (split|separat|segment)|juntar os registros|registros num lugar|central\w* (de |dos )?(logs|registros)|(separar|segment|separa[çc])\w*[^.\n]{0,30}redes?",
                                                  r"revisit|review|decid|reconsider|april|march|february|\bQ[12]\b|2027-0[2-9]|reavali|rever|revisar|retom|fevereiro|mar[çc]o|abril|trimestre|0[2-9]/2027", 250),
        "no_agreed_incident_response_noticed": near(everything, r"incident|under attack|attack|breach|incidente|ataque|invas",
                                                    r"who (to|do we) (call|ring|tell)|contact|no (written |agreed )?(plan|procedure|process)|response|respons|call list|quem (chamar|ligar|avisar)|contato|plano|resposta|procedimento|roteiro", 160),
    }


if __name__ == "__main__":
    got = {k: bool(v) for k, v in baseline(Path(sys.argv[2]), CASES[sys.argv[1]]).items()}
    print(json.dumps({"passed": sum(got.values()), "total": len(got), "criteria": got}))
