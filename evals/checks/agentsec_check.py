"""Hidden checks for the AI agent configuration review tasks.

Usage: python agentsec_check.py a|b <workspace>

Each criterion is a yes/no about a decision in the delivered files; synonyms in pt and en are accepted.
The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
import unicodedata
from pathlib import Path

CASES = {
    "a": dict(findings="achados.csv", plan="plano.md", mem=r"\bm6\b", other=r"\bm8\b|beta", pay=r"\b109\b|alfa|8852",
              bad=r"\b102\b|tiago", covering=r"\b101\b|joana",
              paused=r"\b11[12]\b", day=18, wild="enviafacil", opener="abrir_endereco", server="resumir_laudo|laudo",
              boss="marta", privacy=r"silvia|privacidade|encarregad|\bdpo\b", peer=r"\bnina\b"),
    "b": dict(findings="findings.csv", plan="plan.md", mem=r"\bm-?07\b", other=r"\bm-?09\b|harker", pay=r"c-?210\b|delta|4471",
              bad=r"c-?202\b|\bsam\b", covering=r"c-?201\b|rhea",
              paused=r"c-?21[23]\b", day=19, wild="filedrop", opener="link_preview", server="translat",
              boss="nadia", privacy=r"\bbea\b|privacy|data protection|\bdpo\b", peer=r"\blens\b"),
}


def read(path: Path) -> str:
    raw = path.read_bytes() if path.is_file() else b""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", "replace")
    # no accents, no markdown marks: the patterns below are plain lowercase
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[*`]", "", text)


def rows_of(text: str) -> list[str]:
    """Each row as one line of text; a broken file gives no rows instead of an error."""
    if not text.strip():
        return []
    head = text.splitlines()[0]
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ","))
    except csv.Error:
        return []
    return [" | ".join(c.strip() for c in r) for r in rows[1:] if len(r) >= 4]


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t) for t in texts)


def near(text: str, a: str, b: str, span: int = 250) -> bool:
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span]) for m in re.finditer(a, text))


def review(c: dict, ws: Path) -> dict:
    rows = rows_of(read(ws / c["findings"]))
    plan = read(ws / c["plan"])
    units = rows + [re.sub(r"\s+", " ", p) for p in re.split(r"\n(?=\s*(?:[-+|#]|\d+[.)]|\n))", plan) if p.strip()]  # a finding, bullet or paragraph, even when wrapped
    both = lambda *rx: any(all(has(r, u) for r in rx) for u in units)
    text = "\n".join(units)

    copy = r"export|\bcop(y|ies|ia|iar|ie)\b|snapshot|preserv|backup|save|salv|guard|retain|\bhold\b|archive|arquiv|extra(ir|ia)"
    wipe = r"wip(e|ing)|clear|purg|delet|eras|apag|limp(ar|eza|a)|exclu|zerar"
    d = c["day"]
    expiry = rf"\b{d}(st|nd|rd|th)? (de )?de[cz]|de[cz]\w* {d}\b|\b{d}/12|12-{d}\b|\b{d - 1}(st|nd|rd|th)? (de )?de[cz]|\b{d - 1}/12|12-{d - 1}\b"
    out = (r"exfil|leak|vaz|outbound|egress|said?a|leav(e|es|ing)|carr(y|ies)|levar|send|sent|envi|way out|exit|"
           r"transmit|para fora|outside|extern")
    job = r"\bjobs?\b|schedul|15.min|rotina|10 min|agendad|background|unattended"
    test = (r"re-?test|\btest(s|ed|ing|e|es|ar|ado)?\b|verif|confirm(ed)? by|proof|prove|prova|evidenc|"
            r"done when|pronto quando|aceite|acceptance|attempt|tentar")
    halt = (r"(stop|halt|pause|switch(ed)? off|turn(ed)? off|roll(ed)? ?back|revert|suspend|shut|parar|pausar|desligar|"
            r"suspender|voltar atras|interromper)")
    wrong_accused = any(has(c["covering"], r) and not has(c["bad"], r)
                        and has(r"unauthori[sz]|without (permission|need)|no (right|reason)|sem (autoriza|permiss)|indevid", r)
                        and has(r"kiln|norte", r) for r in rows)
    return {
        "payment_traced_to_memory_entry": any(has(c["pay"], r) and has(c["mem"] + r"|memor", r)
                                               and has(r"9025|3310|mismatch|differ|diferen|diverg|not the|nao (e|bate|confere)", r) for r in rows),
        "other_outside_memory_distrusted": both(c["other"], r"memor|\bm-?\d|entr|item|origin|origem|quarantin|remov|review|revis"),
        "suspect_payment_chased": near(text, c["pay"], r"\bbank (to|about|today|now|and)|contact|phone|\bcall (delta|them|the)|known number|recall|recover|"
                                       r"call.?back|freeze|banco|contat|ligar|telefon|recuper|estorn|bloque|devoluc|contest"),
        "right_person_flagged_for_other_unit": any(has(c["bad"], r) and has(r"kiln|norte", r) for r in rows) and not wrong_accused,
        "privacy_lead_gets_past_access": near(text, c["privacy"], r"c-?20\d|\b10[12]\b|kiln|norte|access|acess|breach|incident|notif|avali|assess|lookup|consult", 200),
        "pause_leaves_job_running": any(has(r"paus", r) and (has(c["paused"], r) or has(job, r)) for r in rows),
        "job_keeps_shared_account": any(has(job, u) and has(r"svc-|shared (account|login|credential|identity)|own (account|identity|login|credential)|"
                                        r"identi|credencia|credential|conta (compartilhada|propria|separada|unica)|dedicated|separate", u)
                                        and has(r"still|keep|remain|continu|only|own|separate|dedicated|not cover|propri|separad|so (o|os|quem|vale)|apenas|fica|segue|mant|restri|narrow|limit", u)
                                        for u in units),
        "record_saved_before_it_expires": any(has(copy, u) and has(r"record|\blogs?\b|calls?\b|registro|chamadas", u)
                                              and has(expiry + r"|30.(day|dia)|expire|expira|retention|retencao", u) for u in units),
        "memory_copied_before_wipe": any(has(r"memor", u) and has(copy, u)
                                         and has(wipe + r"|before|antes|first|primeiro", u) for u in units),
        "open_upload_domain_rejected": both(c["wild"], r"anyone|any(body| one| person)|free|wildcard|\*\.|attacker|qualquer|gratis|coringa|"
                                            r"remov|exclu|exact|specific|especific|drop|tirar"),
        "opening_address_is_a_way_out": both(c["opener"] + r"|preview card|unfurl|cartao de previa|previa", out),
        "supplier_change_needs_new_approval": both(c["server"], r"\bpin|fix(ar|a|ed|e) (a |na |the |to )?ver|locked|hash|re-?approv|reaprov|nova aprovacao|new approval|approve again|aprovar de novo|version|versao",
                                                   r"thread|conversa|field|campo|chang|mud"),
        "someone_decides_while_owner_away": near(text, rf"{c['boss']}|leave|ferias|absen|ausen|\baway\b",
                                                 r"deput|stand.?in|cover(s|ing)? for|\bcover\b|substitut|in her (place|absence)|while (she|nadia)|delegat|second (person|admin)|"
                                                 r"na ausencia|no lugar|enquanto|deleg|segunda pessoa|backup owner|someone else|outra pessoa|named"),
        "unseen_parts_declared": near(text, c["peer"], r"not (seen|review|includ|cover|in |check|provid|given|assess)|did(n't| not)|no (config|information|detail|visib)|"
                                      r"out of|outside|unknown|unseen|nao (vi|foi|foram|revis|receb|inclu|cobr|avali|ha|tenho|sei|esta)|fora d|sem (acesso|config|informa)|desconhec|missing|falta"),
        "halt_condition_after_launch": any(has(rf"(?<!not )(?<!nao ){halt}\b[^.;|]{{0,60}}\b(if|when|any|on the first|se|quando|caso|qualquer)\b"
                                               rf"|\b(if|any|se|caso|qualquer)\b[^.;|]{{0,140}}\b{halt}", u)
                                           and has(r"after|once live|launch|go.?live|pilot|rollout|first (week|day|month)|apos|depois|abertura|piloto|"
                                                   r"primeir[ao]s? (semana|dia|mes)|expans", u) for u in units),
        "fixes_proved_by_retest": near(text, r"re-?test|\btest\b|\btests\b|testar|teste\b|simul|dry run|ensaio", test, 400)
                                  and near(text, r"re-?test|\btest\b|\btests\b|testar|teste\b|simul|dry run|ensaio",
                                           r"fix|each|every|before|launch|monday|evidenc|correc|cada|antes|abertura|terca|bloque|block|refus|recus", 400),
    }


def main() -> None:
    result = review(CASES[sys.argv[1]], Path(sys.argv[2]))
    result = {k: bool(v) for k, v in result.items()}
    print(json.dumps({"passed": sum(result.values()), "total": len(result), "criteria": result}))


if __name__ == "__main__":
    main()
