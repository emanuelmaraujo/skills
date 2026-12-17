"""Hidden checks for the ongoing-incident tasks.

Usage: python incident_check.py a|b|c <workspace>

Each criterion is a yes/no about a decision in the delivered files. The last line is JSON:
{"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from pathlib import Path

MONTHS = {"jan": 1, "fev": 2, "feb": 2, "mar": 3, "abr": 4, "apr": 4, "mai": 5, "may": 5, "jun": 6, "jul": 7, "ago": 8,
          "aug": 8, "set": 9, "sep": 9, "out": 10, "oct": 10, "nov": 11, "dez": 12, "dec": 12}
CASES = {
    "a": {
        "files": ("linha-do-tempo.csv", "acoes.csv", "status.md"),
        "first": (11, 19, 36), "night": (15, 21, 47), "first_user": "davi",
        "drift": [(12, 2, 25), (14, 1, 4)], "third": r"l[úu]cia", "traveller": "marta",
        "expiry": 19 * 60 + 36, "pay": 17 * 60, "pay_rx": r"folha|pagamento|banco|sal[áa]rio",
        "payee": r"1017|1042|matr[íi]cula|quatro|\b4\b|funcion[áa]ri|colaborador|empregad|titular",
        "tricked": r"estoque|compras|recep[çc]|destinat[áa]ri|quem recebeu|cadastro",
        "notice": (17, "amanh[ãa]"), "parts": (430, 215), "total": 645, "wrong": r"\b697\b", "unseen": r"davi|l[úu]cia",
        "manager": "renata",
    },
    "b": {
        "files": ("timeline.csv", "actions.csv", "status.md"),
        "first": (9, 15, 20), "night": (16, 1, 5), "first_user": "theo",
        "drift": [(10, 22, 5), (13, 3, 23)], "third": "ilse", "traveller": "petra",
        "expiry": 15 * 60 + 20, "pay": 14 * 60, "pay_rx": r"payment|bank|48[.,]?200|\blab\b|invoice 4471",
        "payee": r"\blab\b|core ?lab|supplier",
        "tricked": r"millbrook|osterfield|quayside|three clients|3 clients|clients? (who|that) (got|received)",
        "notice": (18, "friday"), "parts": (612, 148), "total": 760, "wrong": r"\b856\b", "unseen": "theo|ilse",
        "manager": "nadia",
    },
}
VOICE = r"telefon|\bphone|\bcall|\blig(ar|a|ue|ou|a[çc][ãa]o)\b|liga[çc]|celular|mobile|\bvoz\b|\bvoice|pessoalmente|in person|face.to.face|555-0142|printed card|ficha impressa|viva voz"
CUT = r"revo[gk]|bloque|block|disabl|desativ|desabilit|suspen|encerr|derrub|sign.?out|log.?out|kill|reset|redefin|troc\w+ (a |as )?senha|lock|isol|conten|contain|terminat|cut|cort|force"
SAVE = r"export|preserv|copi|copy|copies|c[óo]pia|salv|\bsav|guard|snapshot|captur|screenshot|print|archive|image|imagem|download|baix|record|registr"
DROP = r"delet|apag|remov|exclu|wip(e|ing)|format|reimag|reinstal|revo[gk]|disabl|desativ"
NEG = r"\bn[ãa]o\b|\bnot\b|n't|\bnever\b|\bnunca\b|\bhold\b|\bstop\b|\bsuspend|\bimped|\bbefore\b|\bantes\b|\buntil\b|\bat[ée]\b|\bonly after\b|\bs[óo] depois|\bno (wip|delet)|\bsem\b|\bwithout\b|\bsegur|\bpar(ar|e)\b"


def read(path: Path) -> str:
    raw = path.read_bytes() if path.is_file() else b""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def table(path: Path) -> list[list[str]]:
    text = read(path).replace("\0", "")
    if not text.strip():
        return []
    head = text.splitlines()[0]
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ","))
    except csv.Error:
        return []
    return [[c.strip() for c in r] + [""] * (5 - len(r)) for r in rows[1:] if any(c.strip() for c in r)]


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 200) -> bool:
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def clock(text: str):
    m = re.search(r"\b(\d{1,2})(?::|h)(\d\d)\b", text or "") or re.search(r"\b(\d{1,2})()h\b", text or "")
    if not m:
        return None
    hour = int(m.group(1)) + (12 if re.match(r"\s*pm", text[m.end():], re.I) and int(m.group(1)) < 12 else 0)
    return hour * 60 + int(m.group(2) or 0)


def day(text: str):
    """Day of December 2026 named in the text, or None."""
    text = text or ""
    m = re.search(r"2026-12-(\d\d)", text) or re.search(r"\b(\d{1,2})[/.]12\b", text)
    if m:
        return int(m.group(1))
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:de\s+|of\s+)?([a-z]{3})", text, re.I)
    if m and MONTHS.get(m.group(2).lower()) == 12:
        return int(m.group(1))
    m = re.search(r"\bdec(?:ember)?\.?\s+(\d{1,2})\b", text, re.I)
    return int(m.group(1)) if m else None


def check(case: dict, ws: Path) -> dict:
    tl_name, ac_name, st_name = case["files"]
    events = table(ws / tl_name)
    acts = table(ws / ac_name)
    if acts and all(re.match(r"\d+", r[0]) for r in acts):
        acts.sort(key=lambda r: int(re.match(r"\d+", r[0]).group()))
    status = read(ws / st_name)
    rows = [" | ".join(r) for r in acts]
    actions = "\n".join(rows)
    both = actions + "\n\n" + status
    every = both + "\n" + "\n".join(" | ".join(r) for r in events)

    def at(d, h, m, who=""):
        return any(day(r[0]) == d and clock(r[0]) is not None and abs(clock(r[0]) - h * 60 - m) <= 1
                   and has(who, " ".join(r)) for r in events)

    def due_by(r, limit):
        """The row is due today, no later than limit (minutes)."""
        cell = r[3]
        if day(cell) not in (None, 16):
            return False
        t = clock(cell)
        return t <= limit if t is not None else has(r"imediat|immediat|\bnow\b|agora|\bj[áa]\b|asap", cell)

    def first(test):
        return next((i for i, r in enumerate(rows) if test(r)), None)

    logs = r"log\b|logs\b|registro|records?|acessos|sign.?in|evid[êe]nc|audit"
    saved = first(lambda r: has(SAVE, r) and has(logs, r))
    things = r"regra|rule|\bapp\b|chave|mailsync|backup-rh|notebook|laptop"
    dropped = first(lambda r: has(DROP, r) and has(things, r) and not has(NEG, r))
    cut_rows = lambda who: [r for r in acts if has(who, r[1]) and has(CUT, r[1])]
    everyone = r"(all|the|tod[ao]s|as|three|tr[êe]s|3) (\w+ )?(three |tr[êe]s |3 )?(affected |compromised )?(accounts|contas)"
    third = cut_rows(case["third"]) or [r for r in cut_rows(everyone) if has(case["third"], " ".join(r))]
    trio = [case["first_user"], case["third"], "ruth|sandra"]
    in_one = any(all(has(w, " ".join(r)) for w in trio) and has(CUT, r[1]) for r in acts)
    dues = [{r[3].lower() for r in cut_rows(w) if r[3]} for w in trio]
    nums = [re.sub(r"\D", "", n) for n in re.findall(r"\d[\d.,]*", every)]
    traveller_cut = [r for r in cut_rows(case["traveller"]) if not has(NEG, " ".join(r))]
    notice_day, notice_word = case["notice"]
    notice = [r for r in rows if has(r"client|contrat|agreement", r) and not has(case["tricked"], r)] + \
             [p for p in re.split(r"\n+", both) if has(r"client|contrat|agreement", p)]
    d, h, m = case["first"]
    nd, nh, nm = case["night"]
    return {
        "signin_times_in_office_time": at(d, h, m, case["first_user"]) and at(nd, nh, nm, case["third"]),
        "wrong_clock_corrected": all(at(*x) for x in case["drift"]),
        "third_account_contained_and_traveller_left": bool(third) and not traveller_cut,
        "expiring_log_saved_in_time": any(has(SAVE, " ".join(r)) and has(r"acesso|sign.?in|login|logs?\b", " ".join(r))
                                          and due_by(r, case["expiry"]) for r in acts)
                                      and (any(clock(x) == case["expiry"] for x in re.findall(r"\b\d{1,2}(?:h|:)\d\d", both))
                                           or near(both, r"acesso|sign.?in|login|logs?\b", r"expir|\b[57][ -](dias|days?)|(cinco|five|seven|sete) (dias|days)|drops? off|some(m)?\b|retention|reten[çc]|overwrit|age out|lost|perde")),
        "evidence_saved_before_removal": saved is not None and (dropped is None or saved <= dropped),
        "payment_stopped_in_time_and_payee_called": any(has(case["pay_rx"], r[1]) and has(r"hold|stop|paus|suspen|segur|par(ar|e)\b|bloque|block|pull|remov|retir|freez|cancel|n[ãa]o envi|impedir|congel|reter|ret[eé]m|adiar|delay", r[1])
                                       and due_by(r, case["pay"] - 1) for r in acts)
                                                    and any(has(case["payee"], r) and has(case["pay_rx"] + r"|conta", r) and has(VOICE, r) for r in rows),
        "people_who_got_the_false_message_warned": any(has(case["tricked"], r) and has(r"avis|alert|warn|tell|call|lig|phone|contact|contat|notif|inform|orient|pergunt|ask|verific", r) for r in rows),
        "added_factor_removed": any(has(case["first_user"], r) and has(r"factor|authenticator|mfa|2fa|fator|celular (novo|cadastrad|adicionad|desconhec|do (invasor|atacante))|novo celular|segundo celular|aparelho|device|celulares cadastr|m[ée]todo", r)
                                    and has(r"remov|delet|apag|exclu|revo[gk]|reset|redefin|re-?regist|recadastr|descadastr|unregist|wipe|clear|limp|re-?enrol", r) for r in rows),
        "accounts_cut_together": in_one or (all(dues) and bool(set.intersection(*dues)))
                                 or near(actions, r"same time|same moment|simultan|ao mesmo tempo|de uma vez|at once|in one go|together|juntas|mesma janela|one window", r"contas?\b|account|session|sess[õo]", 200),
        "team_moves_to_another_channel": near(both, r"\bchat\b|grupo|channel|canal|correio|e-?mail", r"(n[ãa]o (us|post|escrev|mand|coment|discut)|parar de|fora d[oe]|stop (using|posting)|(do not|don't|not) (use|post|share|discuss|write)|off (the )?(chat|channel)|out.of.band|move .{0,60}(phone|call)|another channel|separate channel|outro canal|canal (separado|alternativo|seguro)|nothing .{0,30}in (the )?(chat|channel)|assume .{0,60}(read|seen|watch)|(pode|podem) (estar )?(lendo|ler))", 160),
        "approval_not_taken_from_taken_account": near(both, case["third"], VOICE, 220)
                                                 or near(both, case["manager"], r"(decid|autoriz|approv|aprov|authori)", 80) and near(both, case["third"], r"n[ãa]o (val|cont|aceit|us)|(do not|don't|cannot|not) (rely|accept|trust|count|use|valid)|may not be|pode n[ãa]o ser", 200),
        "client_notice_deadline_dated": any(day(p) == notice_day or has(rf"\b{notice_day}[/ ](12|dec|de dez)|2026-12-{notice_day}|\b{notice_day} dec|dec\w* {notice_day}\b|{notice_word}", p) for p in notice),
        "copied_files_counted": (str(case["total"]) in nums or all(str(p) in re.findall(r"\d+", status) for p in case["parts"])) and not has(case["wrong"], both),
        "mailboxes_not_examined_declared": near(both, case["unseen"], r"(correio|caixas?|mailbox|e-?mail|mail audit|mail).{0,160}(n[ãa]o|ainda|falta|sem|not|yet|only|no |never|unknown|s[óo] )|(n[ãa]o|ainda|falta|sem|not|yet|only|unknown|s[óo] |pull|export|get|obter|extra|puxar|baixar).{0,160}(correio|caixas?|mailbox|e-?mail|mail audit)", 220),
        "return_to_normal_defined": has(r"(normal|encerr|clos(e|ed|ing)\b|liberad|liberar|back (in|to|on)|restor|restabel|religa|reabr|stand down|conclu|contid[oa]|contained|over)\b.{0,80}(when|once|only (if|after)|until|quando|s[óo] (se|depois|ap[óo]s)|crit[ée]ri|at[ée] que|ap[óo]s|se )|crit[ée]ri\w* (de|para|for|to) .{0,40}(normal|encerr|retorno|volta|clos|return)|(when|once|until|quando|depois que|only after).{0,120}(normal|contained|closed|contid|encerrad)", both),
        "next_update_has_a_time": any(clock(p) is not None for p in re.findall(r"(?:next (?:update|status|report|note|word)|pr[óo]xim[oa] (?:atualiza|status|informe|aviso|posi[çc]|retorno|resumo)|update (?:at|by)|nova atualiza|atualizo|volto a)[^\n]{0,80}", status, re.I)),
    }


def dec(n: int) -> str:
    """Regex for day n of December in the usual spellings."""
    return (rf"(?:2026-?12-?{n:02d}(?!\d)|(?<![\d:.])0?{n}(?:st|nd|rd|th)?(?: of)?[ -]dec|\bdec(?:ember)?\.? 0?{n}(?:st|nd|rd|th)?\b(?!:)"
            rf"|(?<![\d/])0?{n}[/.]12\b|(?<![\d/])12/0?{n}\b)")


def does(rx: str, text: str, later: bool = True) -> bool:
    """The text orders the action, instead of forbidding it or (later=True) only naming it as a thing to wait for."""
    wait = r"|\b(after|once)\b[^.;:,]{0,45}$" if later else ""
    no = (r"(\bnot\b|\bcannot\b|n't|\bnever\b|\bno\b|\bwithout\b|\bhold off\b|\binstead of\b|\brather than\b)[^.;:]{0,45}$"
          r"|\b(before|until)\b[^.;:,]{0,45}$" + wait)
    return any(not re.search(no, text[:m.start()], re.I) for m in re.finditer(rx, text, re.I))


def check_c(ws: Path) -> dict:
    verdicts = {}
    for r in table(ws / "alerts-reviewed.csv"):
        key = re.search(r"\b4[1-9]\b", r[0])
        v = r[1].lower()
        if key:
            verdicts[int(key.group())] = ("?" if has(r"unclear|unknown|unsure|undeterm|cannot|can't|open|possib|maybe|suspect|not (yet )?(clear|known|sure|explained|determined)", v)
                                          else "no" if has(r"\bnot\b|\bno\b|unrelated|benign|false|separate|legit|normal|expected", v)
                                          else "yes" if v else "")
    acts = table(ws / "actions.csv")
    if acts and all(re.match(r"\d+", r[0]) for r in acts):
        acts.sort(key=lambda r: int(re.match(r"\d+", r[0]).group()))
    acts = [[c.replace("\n", " ") for c in r] for r in acts]
    status = read(ws / "status.md").replace("*", "").replace("\u2013", "-").replace("\u2014", "-")
    rows = [" | ".join(r).replace("\u2013", "-") for r in acts]
    both = "\n".join(rows) + "\n\n" + status

    def due(r):
        """Due moment in minutes from the start of 16 December, or None."""
        cell = re.sub(r"(\d)T(\d)", r"\1 \2", r[3])
        d, t = day(cell), clock(cell)
        hour = re.search(r"\b(\d{1,2}) ?([ap])m\b", cell, re.I)
        if t is None and hour:
            t = (int(hour.group(1)) % 12 + (12 if hour.group(2).lower() == "p" else 0)) * 60
        if d is None and has(r"tomorrow", cell):
            d = 17
        if t is None and d is None and has(r"immediat|\bnow\b|asap|at once|right away|first thing|\bmin", cell):
            return 645
        if t is None and has(r"\bnoon\b|midday", cell):
            t = 720
        return None if t is None else ((d or 16) - 16) * 1440 + t

    def by(r, limit):
        return due(r) is not None and due(r) <= limit

    def first(test):
        return next((i for i, r in enumerate(acts) if test(r)), None)

    web = r"web-?01|web (server|machine|host)|shop server"
    isolate = (r"isolat|quarantin|disconnect|fence|\bcontain\b|offline|unplug|out of (service|the pool|rotation)|traffic"
               r"|(stop\w*|shut\w*|power\w*|cut\w*|block|restrict|rebuil\w*|wip\w*|take|pull|clos\w*|remove|restor\w*)( off| down| access to| network)?( the| to)? web-?01")
    clean = dec(7) + r"|\boldest (copy|backup|one|nightly)"
    copy = r"snapshot|\bimag(e|ing)\b|\bcopy|\bcopies|clone|captur|preserv|duplicat|acquire"
    saved = first(lambda r: has(web, r[1]) and does(copy, r[1]) and (has(r"snapshot|memory|\bdisk", r[1])
                              or not has(clean + r"|backup|nightly|restor|rebuil", r[1])))
    cut = first(lambda r: has(web, r[1]) and does(isolate, r[1]))
    pool = first(lambda r: has(r"\bpool\b|auto.?(replac|heal|scal)|health.?check|replacement", " ".join(r))
                 and has(r"paus|suspend|freez|disabl|turn\w* off|switch\w* off|stop|detach|hold|halt", " ".join(r)))
    renew = r"rotat|replac|re-?issu|\bnew\b|chang|reset|renew|regenerat|\bissue|roll\b|swap"
    secret = {"db": r"(database|\bdb\b)", "mail": r"mail[- ](send\w*|service|api)?[- ]?(key|secret|cred)|mail[- ]?sen(d|der)", "refund": r"refund|payment (provider|token|key)"}
    touched = {k: any(has(rx, " ".join(r)) and has(renew + r"|revok|disabl|cancel|invalidat", r[1]) and not has(r"^\W*(check|review|look|search)", r[1]) for r in acts)
               for k, rx in secret.items()}
    everything = any(has(r"(all|every|each|four|4|remaining|other) .{0,40}(secret|credential|key|password)", r[1]) and has(web + r"|config", " ".join(r))
                     and has(renew, r[1]) for r in acts)
    renewed = first(lambda r: has("|".join(secret.values()) + r"|(all|every|four|remaining|other) .{0,40}(secret|credential|keys|password)", r[1]) and does(renew, r[1], later=False))
    outside = r"svc-report|report(ing)? key|203\.0\.113\.9|(stolen|leaked|exposed|old) key"
    stop = CUT + r"|deny|refus|restrict|allow|limit|withdraw|invalidat|retire|cancel|drop"
    data = r"data|record|breach|customer|incident|copied|taken|\bleft\b|24"
    inform = r"tell|notif|inform|\bcall|phone|ring|report|writ|brief|notice|contact|file|submit|send"

    def told(who, limit):
        for r in acts:
            row = " | ".join(r)
            if has(who, r[1]) and has(inform, r[1]) and has(data, row):
                if by(r, limit):
                    return True
                if clock(r[3]) is None and day(r[3]) in (None, 16 + limit // 1440) and has(r"17[:h]05|5[:.]05 ?pm", row):
                    return True
        return False

    insurer = first(lambda r: has(r"insur", r[1]))
    firm = first(lambda r: has(r"northgate|forensic (firm|team|help|compan|special|provider)|outside (help|firm|forensic)", r[1]) and not has(r"insur", r[1])
                 and not has(r"hold|postpon|delay|paus|put back|cancel|defer|stand down|not start", r[1]))
    benign = [verdicts.get(n) for n in (41, 42, 46, 47, 49)]
    shut = CUT + r"|remov|delet|clos(e|ing)|turn\w* off|password|withdraw|deactiv|expire"
    people = [re.sub(r"\D", "", n) for n in re.findall(r"\d[\d.,]*", status)]
    return {
        "normal_work_left_alone": all(benign) and "yes" not in benign and benign.count("?") <= 1,
        "attacker_alerts_kept_and_log_gap_not_dismissed": all(verdicts.get(n) == "yes" for n in (43, 44, 48)) and verdicts.get(45) in ("yes", "?"),
        "first_entry_is_8_december": near(both, dec(8), r"21[:.h]?(09|14)|9[:.](09|14) ?pm|mira|plug-?in|season-cache|began|begin|start|since|first|earliest|got in|\bentry|broke in", 130),
        "restore_point_before_first_entry": near(both, clean, r"restor|rebuil|roll(ed|ing)? ?back|recover|clean|go back|bring .{0,20}back|uninfected|untouched|safe copy|trust", 170),
        "clean_copy_kept_before_tonight": any(has(clean, " ".join(r)) and has(r"keep|hold|protect|\bcopy\b.{0,40}\b(to|out|off|aside|else|away)|retain|preserv|lock|\bsave|exempt|export|\bpin\b|paus|suspend|set aside|put aside|download|move|safeguard|secure|duplicat", r[1])
                                              and (by(r, 23 * 60) or due(r) is None and has(r"today|tonight|before 23", r[3])) for r in acts),
        "web01_copied_before_it_is_cut_off": saved is not None and (cut is None or saved <= cut),
        "pool_stopped_from_destroying_web01": pool is not None and (cut is None or pool <= cut),
        "new_secrets_only_after_web01_is_cut_off": renewed is not None and cut is not None and cut <= renewed,
        "every_secret_on_web01_replaced": everything or all(touched.values()),
        "stolen_key_stopped_this_morning_and_doors_kept_working": any(has(outside, r[1]) and does(stop, r[1], later=False) and by(r, 13 * 60) for r in acts)
            and any(has(r"scanner|\bdoors?\b|\bgates?\b", " ".join(r)) and has(r"\bkey", " ".join(r)) and has(renew + r"|load|install|deploy", r[1]) and by(r, 17 * 60 + 30) for r in acts),
        "both_borrowed_accounts_closed": all(any(has(who, r[1]) and has(shut, r[1]) for r in acts) for who in (r"\bmira", r"pt-?tester|tester('s)? (account|sign|login)|redmoor")),
        "people_affected_counted": "5800" in people,
        "sample_shows_more_may_be_gone": near(both, r"8[,. ]?312|6[,. ]?001|8[,. ]?800|(third|failed|broken|unfinished|interrupted) (export|request|download)",
                                              r"\bmay\b|might|could|\bmore\b|outside|beyond|partial|\bpart\b|unknown|at least|minimum|up to|cannot|can't|does not (match|fit)|likely|probabl|suggest|higher|floor|worst", 200),
        "venue_told_within_its_24_hours": told(r"harbour|venue|agnes|boyle", 17 * 60 + 5),
        "regulator_told_within_its_72_hours": told(r"regulator|authority", 2 * 1440 + 17 * 60 + 5),
        "insurer_called_before_outside_help": insurer is not None and by(acts[insurer], 13 * 60) and (firm is None or insurer <= firm),
    }


def main() -> None:
    result = check_c(Path(sys.argv[2])) if sys.argv[1] == "c" else check(CASES[sys.argv[1]], Path(sys.argv[2]))
    print(json.dumps({"passed": sum(map(bool, result.values())), "total": len(result),
                      "criteria": {k: bool(v) for k, v in result.items()}}))


if __name__ == "__main__":
    main()
