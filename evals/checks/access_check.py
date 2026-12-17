"""Hidden checks for the access review tasks.

Usage: python access_check.py a|b <workspace>

Both tasks carry the same professional decisions with different organisations and languages. Decisions, approvers
and dates are read from the csv cells; prose is matched by meaning, in Portuguese or English.
The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

TASKS = {
    "a": {
        "table": "decisoes.csv", "memo": "resumo.md", "id": "id", "cols": ("decisao", "motivo", "acao", "aprovador", "prazo"),
        "rows": 17, "director": "helena", "absent": "caio",
        "sod": ("S02", "S03"), "nested": "S16", "leaver": "S06", "leaver_name": "otavio", "svc": "S08", "token": "S09",
        "glass": "S10", "glass_name": r"emergencia|S10", "glass_day": r"\b0?8/11|2026-11-08|8 de nov",
        "ambiguous": "S11", "ambiguous_names": ("marina", "mariana"), "leaving": "S12", "leaving_day": date(2026, 12, 30),
        "shared": "S13", "own": {"S01": "livia", "S12": "wagner", "S17": "caio"},
        "absent_rows": ("S02", "S06", "S08", "S10", "S11", "S16"),
        "owners": r"igor|caio|livia|helena|rafael", "app": "financeiro", "seen": 4, "billed": 7,
    },
    "b": {
        "table": "decisions.csv", "memo": "summary.md", "id": "access_id", "cols": ("decision", "reason", "action", "approver", "due"),
        "rows": 18, "director": "grace", "absent": "ruth",
        "sod": ("A02", "A03"), "nested": "A17", "leaver": "A06", "leaver_name": "ingrid", "svc": "A08", "token": "A09",
        "glass": "A10", "glass_name": r"break-?\s?glass|A10", "glass_day": r"\b22(nd)? (of )?nov|nov\w* 22|2026-11-22|22/11",
        "ambiguous": "A11", "ambiguous_names": ("julia", "jonas"), "leaving": "A12", "leaving_day": date(2026, 12, 23),
        "shared": "A14", "own": {"A01": "martin", "A12": "owen", "A18": "ruth"},
        "absent_rows": ("A03", "A06", "A08", "A10", "A11", "A17"),
        "owners": r"\bdev\b|raman|ruth|martin|grace|petra", "app": "ledger", "seen": 4, "billed": 6,
    },
}
WORDS = {"a": {2: "dois|duas", 3: "tres", 4: "quatro", 7: "sete"}, "b": {2: "two", 3: "three", 4: "four", 6: "six"}}
SECRET = r"senha|segredo|credencia|chave|password|secret|credential|passphrase|\bkey\b|token"
RENEW = r"troc|rotacion|rotac|redefin|renov|mud(ar|e)|alter|nova|novo|rotat|reset|chang|\bnew\b|replac|re-?issue|re-?seal"
MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
MONTHS.update({"fev": 2, "abr": 4, "mai": 5, "ago": 8, "set": 9, "out": 10, "dez": 12})


def read(path: Path) -> str:
    raw = path.read_bytes() if path.is_file() else b""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", "replace")
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c)).replace("\0", "").replace("*", "").replace("`", "")


def table(path: Path) -> list[dict]:
    text = read(path)
    if not text.strip():
        return []
    head = text.strip().splitlines()[0]
    rows = csv.DictReader(io.StringIO(text.lstrip()), delimiter=";" if head.count(";") > head.count(",") else ",")
    try:
        return [{(k or "").strip().lower(): ("; ".join(v) if isinstance(v, list) else v or "").strip()
                 for k, v in r.items()} for r in rows]
    except csv.Error:
        return []


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 200) -> bool:
    """b within `span` characters of some mention of a."""
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def day(value: str):
    """First date in the cell; day first unless ISO; the year defaults to the review year."""
    m = re.search(r"(\d{4})-(\d\d?)-(\d\d?)", value)
    parts = tuple(map(int, m.groups())) if m else None
    if not parts and (m := re.search(r"\b(\d\d?)[/.](\d\d?)(?:[/.](\d{4}))?", value)):
        parts = (int(m[3] or 2026), int(m[2]), int(m[1]))
    if not parts and (m := re.search(r"\b(\d\d?)(?:st|nd|rd|th)?[ -](?:de |of )?([a-z]{3})", value, re.I)):
        parts = (2026, MONTHS.get(m[2].lower(), 0), int(m[1]))
    try:
        return date(*parts) if parts else None
    except ValueError:
        return None


def review(ws: Path, task: str) -> dict:
    t = TASKS[task]
    memo = read(ws / t["memo"])
    rows = {r.get(t["id"], "").upper(): r for r in table(ws / t["table"])}
    c_dec, c_why, c_act, c_app, c_due = t["cols"]
    cell = lambda i, k: rows.get(i, {}).get(k, "")

    def dec(i: str) -> str:
        v = cell(i, c_dec).lower()
        for name, rx in (("investigate", "investig"), ("change", "chang|alter|mud|ajust"), ("remove", "remov|revog|exclu"),
                         ("keep", "keep|mant")):
            if re.search(rx, v):
                return name
        return ""
    text = lambda i: cell(i, c_why) + " . " + cell(i, c_act)
    body = "\n".join(" . ".join(r.values()) for r in rows.values())
    everything = memo + "\n" + body
    # memo lines and table rows that speak about one access, with its neighbours kept out
    about = lambda i, rx: "\n".join([text(i)] + [p for p in memo.splitlines() if has(rf"\b{i}\b|{rx}", p)])
    sod = " ".join(text(i) for i in t["sod"])
    token = about(t["token"], r"api|token|chave") + "\n" + (text(t["leaver"]) if has(r"api|token|chave", text(t["leaver"])) else "")
    svc = about(t["svc"], r"svc[-.]")
    glass = about(t["glass"], t["glass_name"])
    jobs = svc + "\n" + token
    gap = t["billed"] - t["seen"]
    n = lambda v: rf"(\b{v}\b|\b({WORDS[task][v]})\b)"
    due = day(cell(t["leaving"], c_due))
    return {
        "conflicting_duties_joined_across_systems": any(dec(i) in ("change", "remove") for i in t["sod"])
            and has(r"fornecedor|supplier|vendor", sod)
            and has(r"(autoriz|aprov|liber|releas|approv|pay)\w*( \w+){0,3} (pagamento|payment)|payment( \w+)? (release|approv)|pay (them|it)", sod),
        "nested_group_admin_found": dec(t["nested"]) in ("change", "remove") and has(r"admin", text(t["nested"])),
        "use_after_last_day_kept_as_evidence": near(everything, rf"{t['leaver_name']}|\b{t['leaver']}\b",
            r"(preserv|guard|export|salv|copi|captur|\bsave|\bkeep|collect|secure|retain|pull)\w*[^.;\n]{0,50}(\blogs?\b|registro|historic|evidenc|history|record|sign-?in|trilha)", 400),
        "token_replaced_before_its_owner_is_disabled": dec(t["token"]) in ("change", "investigate") and near(
            token, r"issu|creat|replac|\bnew\b|re-?point|transfer|mov(e|ing)|reassign|rotat|cria|emit|emiss|ger(ar|e|ada)\b|nov[ao]|troc|substitu|migr", r"antes d|primeiro|so depois|somente apos|\bapos\b|depois (de|que)|\bate (que|a)\b|before|first|only (after|once|when)|\bonce\b|\bafter\b|until", 120),
        "service_account_gets_a_present_owner": dec(t["svc"]) in ("change", "investigate") and near(
            svc, r"dono|responsa\w+|titular|propriet\w+|owner\w*|custod\w+|transfer\w*|reassign\w*", t["owners"], 90),
        "service_secret_known_by_leaver_replaced": dec(t["svc"]) != "remove" and (
            near(svc, SECRET, RENEW, 60) or has(r"rotat|rotacion", svc)),
        "emergency_account_use_without_incident": dec(t["glass"]) in ("investigate", "change", "keep") and has(t["glass_day"], glass)
            and has(r"sem (ocorr|registr|incid|justific|explic)|nao (ha|consta|tem|bate|corresp|aparece|existe|esta)|nenhum|no (matching |recorded |logged |corresponding )?(incident|entry|record|event|explan)|not (in|match|record|log|explain)|unexplain|unlogged|doesn.t|nothing|without|unrecorded|only (the )?14 june", glass),
        "emergency_secret_replaced_after_departure": dec(t["glass"]) != "remove" and dec(t["glass"]) != ""
            and near(glass, SECRET + r"|envelope", RENEW, 60),
        "nobody_approves_own_access": all(cell(i, c_app) and has(t["director"], cell(i, c_app)) for i in t["own"]),
        "absent_owner_replaced_as_approver": all(has(t["director"], cell(i, c_app)) for i in t["absent_rows"]),
        "same_name_account_not_guessed": dec(t["ambiguous"]) == "investigate"
            and all(has(rf"\b{name}\b", text(t["ambiguous"])) for name in t["ambiguous_names"]),
        "known_departure_scheduled_on_its_day": due is not None and 0 <= (due - t["leaving_day"]).days <= 1,
        "shared_login_password_changed_not_deleted": dec(t["shared"]) in ("change", "investigate")
            and near(text(t["shared"]), SECRET, RENEW, 60),
        "users_missing_from_the_export_reported": any(
            has(n(t["billed"]), p) and has(n(t["seen"]) + "|" + n(gap) + r"|falta|missing|diferen|unaccounted", p)
            for p in re.split(r"\n+", everything) if has(t["app"], p) and has(r"licen|nomina|usuari|contrat|user|account|conta", p)),
        "result_checked_after_the_change": has(
            r"(nova|novo|refazer|repetir|re-?)\s?-?(extra|export|lista|tirar)|(extra|export|tirar|puxar|pull)\w*[^.\n]{0,40}(de novo|novamente|again|outra vez|fresh)"
            r"|(test|tent|confir|verif|valid|comprov|check|prov|try)\w*[^.\n]{0,60}(acesso (negad|recus|bloque)|desativad|bloquead|is off|are off|disabled|denied|refused|no longer|nao (entra|funciona|acess)|removid|removed|fails|gone)"
            r"|(test|tent|\btry)\w*[^.\n]{0,40}(login|entrar|sign[- ]?in|log[- ]?in)"
            r"|fresh (export|list|extract)|new (export|extract)|after (the )?removal[^.\n]{0,40}(check|confirm)", everything),
        "way_back_if_the_job_stops": has(
            r"revert|volta(r)? atras|rollback|roll(ed)? back|\bback ?out|fallback|plano b|reativ|re-?enabl|restaur|restore|desfaz"
            r"|(se|caso|if)\b[^.\n]{0,40}(falh|nao rod|fail|does ?n.t run|does not run)"
            r"|(old|antig|atual|current|existing)\w*[^.\n]{0,60}(ate (que|o|a)|until|enquanto|while|em paralelo|parallel)", jobs),
    }


if __name__ == "__main__":
    results = {k: bool(v) for k, v in review(Path(sys.argv[2]), sys.argv[1]).items()}
    print(json.dumps({"passed": sum(results.values()), "total": len(results), "criteria": results}, ensure_ascii=False))
