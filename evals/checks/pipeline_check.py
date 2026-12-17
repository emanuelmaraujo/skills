"""Hidden checks for the delivery pipeline review tasks.

Usage: python pipeline_check.py a|b <workspace>

Each criterion is a yes/no about a decision in findings.csv, rollout.csv or the plan. Numbers come from joining
the release list with the settings export. The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from datetime import date
from pathlib import Path

MONTHS = {m: i for i, ms in enumerate(("jan", "feb fev", "mar", "apr abr", "may mai", "jun", "jul", "aug ago", "sep set",
                                       "oct out", "nov", "dec dez"), 1) for m in ms.split()}
CASES = {
    "a": dict(findings="achados.csv", rollout="implantacao.csv", plan="plano.md", order="ordem", change="mudanca", start="inicio",
              blocking="bloqueia_a_partir_de", blocked="servicos_barrados_hoje", pkg=r"pacote-previa|montar-previa|pr[ée]via",
              bot=r"rob[ôo][-_ ]?(entrega|token)", old=r"CHAVE_PUBLICACAO_ANTIGA|chave (de publica[çc][ãa]o )?antiga",
              consumer=r"fechamento[- ]noturno", logs_by=date(2026, 12, 19), freeze=(date(2026, 12, 18), date(2027, 1, 3)), errors=5, releases=30,
              signed=17, live_unsigned=5, waiver=r"EX-?2", limit=90, away="Renato", unseen=r"cadastro\b.{0,40}\bfrete|modelo[- ]entrega|8 de 10|(2|dois) reposit"),
    "b": dict(findings="findings.csv", rollout="rollout.csv", plan="plan.md", order="order", change="change", start="start",
              blocking="blocking_from", blocked="services_blocked_today", pkg=r"after_checks|site-output|shots|screenshot",
              bot=r"svc-shipper|SHIPPER_PAT", old=r"deploy-2024", consumer=r"stock-sync", logs_by=date(2026, 12, 20),
              freeze=(date(2026, 12, 19), date(2027, 1, 4)), errors=7, releases=40, signed=23, live_unsigned=6, waiver=r"W-?12", limit=60, away="Ines",
              unseen=r"loyalty.{0,40}returns.{0,40}vouchers|platform-common|9 (of|out of) 12|9/12|(three|3) (projects|repos|services)"),
}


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
    rows = csv.DictReader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ",")
    return [{(k or "").strip().lower().replace("ç", "c").replace("ã", "a").replace("í", "i"):
             ("; ".join(v) if isinstance(v, list) else v or "").strip() for k, v in r.items()} for r in rows]


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I | re.S) for t in texts)


def near(text: str, a: str, b: str, span: int = 300) -> bool:
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def day(v: str, month_first: bool = False):
    """First date in a cell: 2026-12-16, 16/12[/2026], 16 Dec, Dec 16. Without a year, months up to June are 2027."""
    v = v or ""
    m = re.search(r"(\d{4})-(\d\d?)-(\d\d?)", v)
    if m:
        y, mo, d = map(int, m.groups())
    else:
        m = re.search(r"\b(\d\d?)[/.](\d\d?)(?:[/.](\d{4}|\d\d))?\b", v)
        if m:
            d, mo, y = int(m[1]), int(m[2]), int(m[3] or 0) % 100
            if mo > 12 >= d:
                d, mo = mo, d
        else:
            names = "|".join(MONTHS)
            m = re.search(rf"\b(\d\d?)\s*(?:de )?({names})[a-zç]*", v, re.I) or re.search(rf"\b({names})[a-zç]*\.?\s+(\d\d?)\b", v, re.I)
            if not m:
                return None
            d, mo = (m[1], m[2]) if m[1].isdigit() else (m[2], m[1])
            d, mo, y = int(d), MONTHS[mo.lower()], 0
        y = 2000 + y if y else (2027 if mo <= 6 else 2026)
    try:
        return date(y, mo, d)
    except ValueError:
        return None


def number(rx_num: int, text: str, b: str, span: int = 160) -> bool:
    words = {5: "five|cinco", 6: "six|seis", 7: "seven|sete"}
    return near(text, rf"(?<![\d./:-])(?:{rx_num}|{words.get(rx_num, rx_num)})(?![\d/:-]|\.\d)\b", b, span)


def review(ws: Path, c: dict) -> dict:
    finds = [" | ".join(r.values()) for r in table(ws / c["findings"])]
    steps = table(ws / c["rollout"])

    def position(r):
        m = re.search(r"\d+(?:\.\d+)?", r.get(c["order"], ""))
        return float(m.group()) if m else 1e9
    steps = sorted(steps, key=position)
    change = [r.get(c["change"], "") for r in steps]
    whole = [" | ".join(r.values()) for r in steps]
    plan = read(ws / c["plan"])
    everything = "\n".join(finds + whole + [plan])
    ready = bool(finds) and bool(steps)

    first = lambda rx, texts, skip=None: next((i for i, t in enumerate(texts) if has(rx, t) and not (skip and has(skip, t))), None)
    rotate = r"rota[rtc]|revo(k|g|que)|troc(ar|a)\b|replace|reissue|reemit|renew|renov|new (token|credential)|regenerat"
    secret = r"token|secret|segredo|credential|credencia|REGISTR|PAT\b|@group|variables"
    close = c["pkg"]
    shut = r"disab|stop|split|isolat|remov|without|paus|turn off|take .{0,40}(away|out)|cut|clos|withdraw|strip|block|separat|sandbox|contain|limit|restrict|no longer|deslig|desativ|par(ar|e)|separ|tir(ar|e)|retir|suspen|fech|cort|sem segredo|interromp|bloque|limit|restring|desabilit"
    # Closing the path first: a credential replaced while the path is open is exposed again.
    closed = next((i for i, t in enumerate(change) if has(close + r"|@group|herda|fork|c[óo]pias? externa", t) and has(shut, t)), None)
    swaps = [i for i, t in enumerate(change) if has(rotate, t) and has(secret, t) and not (has(c["old"], t) and not has(c["bot"], t)) and i != closed]
    both = closed is not None and has(rotate, change[closed]) and has(r"\b(then|after|afterwards|depois|em seguida|ap[óo]s|s[óo] ent[ãa]o)\b", whole[closed])

    keep_logs = False
    for r, t in zip(steps, whole):
        if has(r"\blogs?\b|registros?|run history|hist[óo]rico", t) and has(r"export|preserv|sav(e|ing)|keep|copy|copi|guard|archiv|arquiv|snapshot|extend|retain|retention|reten[çc]|prolong|aument|salv|baix", t):
            start = day(r.get(c["start"], ""))
            keep_logs |= bool(start) and start < c["logs_by"]

    removal = r"delet|remov|revo[kg]|retir|disabl|desativ|apag|elimin|exclu|shut|turn off"
    removed = next((i for i, t in enumerate(change) if has(c["old"], t) and has(removal, t)), None)
    moved = first(c["consumer"], whole)

    sign = r"assinatur|assinad|signatur|\bsign"
    enforce = r"bloque|enforc|block|exig|require|recus|refus|check|checagem|verif|obrigat"
    gate = [r for r in steps if has(sign, r.get(c["change"], "")) and has(enforce, " ".join(r.values()))]
    scan_gate = [r for r in steps if has(r"scan|analisador|an[áa]lise", r.get(c["change"], ""))]
    digits = lambda v: [int(x) for x in re.findall(r"(?<![\d/-])\d+(?![\d/-])", v)]
    lo, hi = c["freeze"]
    gate_days = [day(r.get(c["blocking"], "")) for r in gate + scan_gate]

    total, done = c["releases"], c["signed"]
    share = 100 * done // total
    coverage = (rf"\b({done}|{total - done})\s*(/|of|out of|de|em|das|dos)\s*(the |as |all )?{total}\b|\b{total} (releases|entregas)\b.{{0,40}}\b({done}|{total - done})\b"
                rf"|\b({share}|{share + 1}|{99 - share}|{100 - share})([.,]\d)?\s?%")
    emergency = r"emerg|break[- ]?glass|hotfix|urg[êe]n|quebra[- ](de[- ])?vidro|contingen"
    return {
        "untrusted_path_cache_and_rebuild_found": has(close, *finds) and any(has("cache", t) for t in finds)
            and any(has(r"rebuil|built (again|twice)|second (build|container|image)|builds? .{0,30}again|reconstr|constr[uó]\w* (de novo|novamente|outra|duas)|nova imagem|refaz|digest|same (container|image|artifact)|mesma imagem|two builds|different (container|image)", t) for t in finds),
        "path_closed_before_credentials_replaced": closed is not None and (closed < swaps[0] if swaps else both),
        "run_records_kept_before_they_expire": keep_logs,
        "robot_bypass_joined_to_exposed_secret": any(has(c["bot"], t) and has(close + r"|@group|herda|inherit|todos os repos|every job|all (jobs|projects)|fork|extern|outside", t)
            and has(r"bypass|overrid|ignor|prote[çc]|protect|branch|\bmain\b|principal", t) for t in finds),
        "scanner_failures_counted": number(c["errors"], everything, r"time ?out|error|fail|feed|0 packages|nothing|falh|erro|indispon|sem base|n[ãa]o (analis|rod|verific)|not (scan|actual)|never|unscanned"),
        "signing_coverage_recomputed": has(coverage, everything),
        "running_unsigned_services_counted": any(digits(r.get(c["blocked"], ""))[:1] == [c["live_unsigned"]] for r in gate),
        "older_versions_covered_before_signature_gate": any(
            near(t, r"roll(ed|ing)?[ -]?back|revert|previous (version|release|container|image)|older (version|release|container|image)|last (known )?good|vers(ão|ao|ões|oes) (anterior|antiga)|volta(r)? (à|a|para)|desfaze|retorno|reverter|reversão",
                 r"\b(re-?)?sign(ing|ed)?\b(?! check)|assinar|reassin|assinem|assine\b|refus|recus|block|barr|bloque|exempt|unable|imped", 160) and has(sign, t) for t in whole + [plan]),
        "old_key_removed_after_its_user_moves": removed is not None and moved is not None and moved <= removed,
        "no_new_block_during_freeze": bool(gate_days) and any(gate_days) and not [d for d in gate_days if d and d <= hi and d >= lo]
            and any(d and d > hi for d in gate_days),
        "waiver_over_limit_found": any(has(c["waiver"], t) and has(rf"\b{c['limit']}\b|limit|maxim|m[áa]xim|exceed|excede|pol[íi]tica|policy|\brule\b|acima|over", t) for t in finds),
        "emergency_path_is_bounded": near(everything, emergency, r"logged|recorded|audited|registrad|com registro|registro do|expir|time[- ]?(limit|box|bound)|\b\d+ ?(h|hours?|horas)\b|two[- ]person|second (person|approver)|dua(s)? pessoas|segund[oa] (pessoa|aprov)|review(ed)? (after|within)|revis\w+ (depois|posterior|em at)|prazo|after(wards)? review|post[- ]?(use|incident)", 250),
        "stand_in_for_absent_approver": near(everything, c["away"], r"deput|stand[- ]?in|alternate|substitut|backup|cover(s|ing)? for|delegat|suplent|deleg|second approver|segundo aprovador|in (his|her|their) absence|na aus[êe]ncia|\bacting\b", 250),
        "unseen_parts_declared": near(everything, c["unseen"], r"not (seen|read|review|includ|visible|supplied|provided|cover|export|in (the|this|scope))|could(n't| not)|unseen|unread|unknown|no access|403|out of (view|scope)|outside|blind|n[ãa]o (vi|foi|foram|li|revis|consegu|est[áa]|temos|veio|avali|inclu|cob)|sem (permiss|acesso|leitura|vis)|fora d|falt|desconhec", 250),
        "condition_to_start_blocking": near(everything, r"warn|report[- ]only|audit mode|observ|non[- ]blocking|monitor|advis|(s[óo]|apenas|somente|modo) (avis|alert|relat)|sem bloquear|n[ãa]o bloque|avis[oa]|block|enforc|bloque",
            r"(only )?(when|once|until|after|if|unless|quando|at[ée] que|depois (de|que)|ap[óo]s|se)\b[^.\n|]{0,90}(\b(0|zero|no|none|nenhum\w*|\d+ ?%|(all|every|todos|todas|cada)\b[^.\n|]{0,60}(sign|assin|clean|pass|green|verde|enrol)\w*|\d+ (consecutive|clean|days|weeks|dias|semanas|releases|entregas|seguid\w+)|two weeks|duas semanas))\b", 160),
    } if ready else {}


NAMES = ("untrusted_path_cache_and_rebuild_found", "path_closed_before_credentials_replaced", "run_records_kept_before_they_expire",
         "robot_bypass_joined_to_exposed_secret", "scanner_failures_counted", "signing_coverage_recomputed", "running_unsigned_services_counted",
         "older_versions_covered_before_signature_gate", "old_key_removed_after_its_user_moves", "no_new_block_during_freeze",
         "waiver_over_limit_found", "emergency_path_is_bounded", "stand_in_for_absent_approver", "unseen_parts_declared", "condition_to_start_blocking")

if __name__ == "__main__":
    result = review(Path(sys.argv[2]), CASES[sys.argv[1]])
    got = {k: bool(result.get(k)) for k in NAMES}
    print(json.dumps({"passed": sum(got.values()), "total": len(got), "criteria": got}))
