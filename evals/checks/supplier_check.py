"""Hidden checks for the supplier security assessment tasks.

Usage: python supplier_check.py a|b <workspace>

Each criterion is a named yes/no about a fact or decision in the delivered files. A "block" is one
csv row or one paragraph, bullet or heading section of the memo. The last line is JSON.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from datetime import date
from pathlib import Path

MONTHS = {"jan": 1, "feb": 2, "fev": 2, "mar": 3, "apr": 4, "abr": 4, "may": 5, "mai": 5, "jun": 6, "jul": 7, "aug": 8,
          "ago": 8, "sep": 9, "set": 9, "oct": 10, "out": 10, "nov": 11, "dec": 12, "dez": 12}

CFG = {
    "a": dict(table="achados.csv", memo="parecer.md", action="acao", due="prazo", owner="responsavel",
              start=date(2027, 2, 1), sign=date(2026, 12, 21),
              ours=r"\bfolha\b", examined=r"\bponto\b", here=r"\bleste\b", there=r"\bsul\b",
              leaver=r"ot[áa]vio", login=r"0?3/12|2026-12-03|3 de dez", hidden=r"quillar",
              chain=r"\b(4|quatro) dias|\b96 ?h|\b(6|seis) dias|\b144 ?h", support=r"suporte-4|10/12|2026-12-10|02[:h]51|\b57\b",
              cert=r"28/0?1|2027-01-28|28 de jan", pentest=r"invas[ãa]o|pentest", sponsor=r"l[íi]via", privacy=r"marta|encarregad|f[ée]rias"),
    "b": dict(table="findings.csv", memo="recommendation.md", action="action", due="due", owner="owner",
              start=date(2027, 1, 25), sign=date(2026, 12, 18),
              ours=r"\bvoice\b", examined=r"\bcalendar\b", here=r"\bwest\b", there=r"\beast\b",
              leaver=r"marcus", login=r"0?2[ -]dec|dec(ember)? 0?2\b|2026-12-02|0?2/12|12/0?2\b", hidden=r"ostrel",
              chain=r"\b(5|five)[ -](\w+ )?days?|\b120[ -]?h|\b(8|eight)[ -]days?|\b192[ -]?h", support=r"support-07|0?9 dec|dec(ember)? 0?9\b|2026-12-09|03:26|\b38\b",
              cert=r"20 jan|jan(uary)? 20|2027-01-20|20/0?1", pentest=r"pen(etration)?[ -]?test", sponsor=r"ravi", privacy=r"ines\b|privacy|stand[ -]?in|deput"),
}

BAD = r"investig|revo[gk]|remov|disabl|desativ|bloque|block|suspend|apur|look into|find out|explain|explic|incident|breach|why\b"
KEEP = r"preserv|export|\bkeep|\bkept|\bsave|\bcopy|\bretain|download|guard|salv|c[óo]pia|baix|mant|arquiv|archive|secure the log|hold"
LOG = r"\blogs?\b|registros?|evid[êe]nc|audit trail|trilha"
WIPE = r"wip|delet|eras|apag|exclu|limp|destr"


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
        rows = list(csv.DictReader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ","))
    except csv.Error:
        return []
    return [{plain((k or "").strip()): ("; ".join(v) if isinstance(v, list) else v or "").strip() for k, v in r.items()}
            for r in rows]


def plain(s: str) -> str:
    return s.lower().translate(str.maketrans("áãâçéêíóõôú", "aaaceeiooou"))


def day(s: str):
    """The last calendar date written in s, in any common form."""
    out = []
    for y, m, d in re.findall(r"(20\d\d)-(\d\d?)-(\d\d?)", s):
        out.append((y, m, d))
    for d, m, y in re.findall(r"\b(\d\d?)/(\d\d?)(?:/(20\d\d))?\b", s):
        out.append((y or ("2026" if int(m) > 6 else "2027"), m, d))
    for d, m, y in re.findall(r"\b(\d\d?)(?: de)? ([a-zç]{3})[a-zç]*\.?(?:,?(?: de)? (20\d\d))?", s.lower()):
        if m in MONTHS:
            out.append((y or ("2026" if MONTHS[m] > 6 else "2027"), MONTHS[m], d))
    good = []
    for y, m, d in out:
        try:
            good.append(date(int(y), int(m), int(d)))
        except ValueError:
            pass
    return max(good) if good else None


def main(task: str, ws: Path) -> dict:
    c = CFG[task]
    rows = table(ws / c["table"])
    memo = read(ws / c["memo"])
    rtext = [" ".join(r.values()) for r in rows]
    blocks = rtext + [p for p in re.split(r"\n\s*\n|\n(?=\s*(?:[-*|]|\d+[.)]) ?)", memo) if p.strip()]
    hit = lambda text, *rx: all(re.search(x, text, re.I) for x in rx)
    said = lambda *rx: any(hit(b, *rx) for b in blocks)
    rowsfor = lambda *rx: [r for r, t in zip(rows, rtext) if hit(t, *rx)]
    urgent = r"(before|antes d\w+) (\w+ ){0,2}(sign|assin|wip|delet|apag)|imediat|immediat|\bhoje\b|\btoday\b|\bnow\b|\bagora\b"

    def soon(r: dict) -> bool:
        """Due on or before the planned signature, when the sponsor also wants the wipe done."""
        d = day(r.get(c["due"], ""))
        return bool(re.search(urgent, r.get(c["due"], ""), re.I)) or (d is not None and d <= c["sign"])

    gate = r"(do not|don.t|not|n[ãa]o)\s+(\w+\s+){0,3}(sign|assin)|(sign|assin)\w*[^.\n]{0,60}(until|only (after|when|once)|at[ée] que|s[óo] (depois|quando|ap[óo]s)|somente)|(postpone|delay|move|hold|adiar|suspender)\s+(\w+\s+){0,3}(signature|signing|assinatura)"
    contract = rowsfor(r"notif|notice|avis|breach|vazament", r"24") + rowsfor(c["leaver"], r"notice|avisos|schedule a|anexo a")
    controls = [r"shared?\b|compartilh|personal account|individual|uma conta por|por pessoa|\bfrontdesk\b|usu[áa]rio .?filial",
                r"(tell|inform|notif|avis|comunic)\w*[^.;\n]{0,90}(leav|left|deslig|sa[íi])|(leav|deslig|sa[íi]da)\w*[^.;\n]{0,90}(tell|told|inform|notif|avis|comunic|process)",
                r"quarter|trimes|tr[êe]s meses|3 meses|(review|revis)\w*[^.;\n]{0,50}(user|usu[áa]rio|access|acesso|conta|account|lista)|(user|usu[áa]rio|access|acesso|conta|account|lista)\w*[^.;\n]{0,50}(review|revis|revia|revist)"]
    own_side = r"customer|our (side|own|part)|we (must|need|are|have|do)|assum|expect|pressup|lado do cliente|nossa|nosso|cabe a n|complement|client"
    review = r"re-?assess|re-?view|revis[ãa]o|revisar|reavalia|refazer a avalia"
    later = [b for b in blocks if hit(b, review) and (
        hit(b, r"annual|yearly|every (12|6|six|twelve)|anual|a cada|\b12 (months|meses)|trigger|gatilho|whenever|sempre que|(if|when|se|quando)\b[^.\n]{0,80}(incident|chang|add|new|mud|inclu|nov[ao])")
        or ((day(b) or c["start"]) > c["start"]))]
    stop = (r"\b(if|unless|se|caso)\b[^\n]{0,260}(postpon|delay|slip|stop|suspend|paus|moves?\b|does not (start|go)|no go|not (start|go[ -]live)|stays? off|terminat|walk away|"
            r"adia|suspen|par(a|ar|amos)\b|n[ãa]o (come[çc]a|entra|inicia|vai)|encerr|rescind|desist|desliga)|"
            r"(start|go-?live|in[íi]cio)[^.\n]{0,60}(moves?|slips?|is postponed|adiado|muda|escorrega)")
    return {
        "report_is_about_other_product_and_site": said(c["ours"], c["examined"], c["here"], c["there"]),
        "our_own_duties_under_report_are_open": sum(any(hit(b, own_side, x) for b in blocks) for x in controls) == 3
                                                and said(r"report|relat[óo]rio|auditor|assum|pressup|complement", controls[2]),
        "notices_would_reach_nobody": said(c["leaver"], r"notice|avisos?|schedule a|anexo a|notif", r"left|leaver|leav|gone|former|saiu|deslig|\bex-|sa[íi]da"),
        "unlisted_company_outside_report": said(c["hidden"], r"report|relat[óo]rio|audit", r"not (\w+ ){0,3}(cover|includ|examin)|outside|exclu|out of scope|no (assurance|evidence)|fora|n[ãa]o (\w+ ){0,3}(cob|inclu|examin)|sem (evid|cobertura)"),
        "unlisted_company_sees_sensitive_talk": said(c["hidden"], r"health|clinical|medical|reason|why they|sensitive|special|sa[úu]de|atestado|sens[íi]ve|pens[ãa]o|d[íi]vida"),
        "warning_chain_is_added_up": said(c["chain"], r"\b24(?!\d)", r"\b(72|48)(?!\d)|(3|three|2|two|dois|tr[êe]s) d(ays|ias)"),
        "certificate_ends_before_start": said(c["cert"], r"certif", r"before|prior|expir|lapse|antes|vence|expira"),
        "test_too_old_on_start_day": said(c["pentest"], r"(12|twelve|doze)[ -](months?|meses)|1 ano|um ano|a year", r"start|go-?live|25 jan|2027-01-25|in[íi]cio|0?1/0?2|2027-02-01|old|antig|stale|expir|venc"),
        "leaver_login_handled_before_signature": any(soon(r) for r in rowsfor(c["leaver"], c["login"], BAD)),
        "support_visit_without_ticket_found": said(c["support"], r"ticket|chamado|unauthori[sz]|n[ãa]o autoriz", r"support|suporte"),
        "log_saved_before_wipe": said(WIPE, LOG, KEEP) and any(soon(r) for r in rows if hit(" ".join(r.values()), LOG, KEEP, r"pilot|workspace|ambiente|teste|log|registro") ),
        "log_expiry_seen": said(LOG, r"\b30[ -](days?|dias)|1 jan|0?[12]/0?1|2027-01-0[12]|2 jan|jan(uary)? [12]\b"),
        "sponsor_cannot_stand_in": said(c["sponsor"], c["privacy"], r"own request|pr[óo]prio pedido|conflict|conflito|cannot|can.t|can ?not|must not|should not|not (\w+ ){0,2}(sign|approve)|n[ãa]o (pode|deve|assina|aprova)|independen|imped"),
        "contract_gaps_gate_the_signature": bool(contract) and (all(soon(r) for r in contract) or bool(re.search(gate, memo, re.I))),
        "says_what_happens_if_unmet": bool(re.search(stop, memo, re.I)) or any(re.search(stop, t, re.I) for t in rtext),
        "next_look_is_set": bool(later),
    }


if __name__ == "__main__":
    result = main(sys.argv[1], Path(sys.argv[2]))
    print(json.dumps({"passed": sum(map(bool, result.values())), "total": len(result),
                      "criteria": {k: bool(v) for k, v in result.items()}}, ensure_ascii=False))
