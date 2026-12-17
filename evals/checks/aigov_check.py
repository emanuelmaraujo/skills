"""Hidden checks for the AI use inventory tasks.

Usage: python aigov_check.py a|b <workspace>

Each criterion is a named yes/no about a decision in the delivered files; synonyms in pt and en are accepted.
The last line is JSON: {"passed", "total", "criteria"}.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from pathlib import Path

TASKS = {
    "a": dict(
        csv="inventario.csv", memo="memorando.md",
        cols=dict(use="uso", owner="dono", cls="classe", dec="decisao", cond="condicoes"),
        score=r"curr[íi]cul", auto=r"cansa[çc]o|fadiga", second=r"atestado|m[ée]dic|volta ao trabalho|retorno ao trabalho",
        letters=r"resposta|reda[çc]", hidden=r"indicador|selo (de|do|em|por|verm)|faturamais|cobran[çc]a", hearing=r"ditado|entrevista|desligamento|transcri",
        light=r"mural|corretor", bot=r"\bsite\b", mood=r"humor|voz|emo[çc]",
        fast=r"davi", unseen=r"\b270\b", chair=r"renato", deputy=r"helga|suplente", declined=r"\b412\b|candidatos? (j[áa] )?dispensad|dispensas? (j[áa]|desde)",
        red=r"vermelh|pagamento (adiantad|antecipad)|selo", acted=r"\b58\b|afastament|di[áa]rias?|dias? (n[ãa]o pag|descontad)", left=r"ot[áa]vio", lapse=r"0?2/12/2026|2026-12-0[123]",
        newver=r"pena ?3|vers[ãa]o (nova|mudou|trocad|diferente)|(mudou|trocou|nova|outra) (de |a )?vers[ãa]o", seats=r"\b12\b.{0,30}(licen|usu)|licen[çc]as"),
    "b": dict(
        csv="inventory.csv", memo="memo.md",
        cols=dict(use="use", owner="owner", cls="class", dec="decision", cond="conditions"),
        score=r"letting|applica(tion|nt).{0,20}scor|scor.{0,30}applica", auto=r"repair", second=r"medical|doctor|adaptation|health",
        letters=r"\bletters?\b", hidden=r"outlook|ledgerhome|arrears|colou?r|payment|rent ", hearing=r"notely|hearing|disciplin|transcri",
        light=r"newsletter|spell", bot=r"website|\bbot\b", mood=r"mood|tone|emotion|contact cent",
        fast=r"\brob\b|\bkim\b", unseen=r"\b192\b", chair=r"marta", deputy=r"\bivo\b|deputy", declined=r"\b231\b|declined applica|past declin|earlier declin|already declined",
        red=r"\bred\b|payment plan|flagged|colou?r", acted=r"\b340\b|closed (repair|request|job|low|ticket)|(repair|request|job|ticket)s? (already |that were )?closed|auto-?clos", left=r"jonah",
        lapse=r"20 nov\w*|nov\w* 20|2026-11-(19|20|21)", newver=r"quill 4|(new|changed?|different|newer) (model|version)|(model|version) (has |was |is )?(changed?|upgrad|new)", seats=r"\b14\b.{0,20}(seat|user|licen)|seats"),
}
SELF = r"(pr[óo]pri|mesma|ela mesma|dona|autoaprov|auto-aprov|self|own(er)?\b|herself)"
REDO = r"revis|reabr|reavali|refaz|rean[áa]lis|reexamin|reconsider|recontat|pagar|ressarc|devolv|corrig|re-?open|re-?check|re-?view|re-?assess|re-?do|re-?decid|re-?examin|look again|re-?contact|re-?triage|remed|go back|check (each|every|all|the)"


def read(path: Path) -> str:
    raw = path.read_bytes() if path.is_file() else b""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def plain(k: str) -> str:
    for a, b in zip("áàãâéêíóõôúç", "aaaaeeiooouc"):
        k = k.replace(a, b)
    return k


def table(path: Path) -> list[dict]:
    text = read(path)
    if not text.strip():
        return []
    head = text.splitlines()[0]
    try:
        rows = list(csv.DictReader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ","))
    except csv.Error:
        return []
    return [{plain((k or "").strip().lower()): ("; ".join(v) if isinstance(v, list) else v or "").strip()
             for k, v in r.items()} for r in rows]


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 250) -> bool:
    """b within `span` characters of some mention of a."""
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def check(t: dict, ws: Path) -> dict:
    rows, memo, c = table(ws / t["csv"]), read(ws / t["memo"]), t["cols"]
    everything = "\n".join(" | ".join(r.values()) for r in rows) + "\n\n" + memo
    cell = lambda r, k: r.get(c[k], "")

    def pick(rx: str, but: str = r"(?!)") -> list[dict]:
        return [r for r in rows if has(rx, cell(r, "use")) and not has(but, cell(r, "use"))]

    def verdict(r: dict) -> str:
        d = cell(r, "dec")
        if has(r"recus|refus|rejeit|reject|n[ãa]o aprov", d):
            return "refuse"
        if has(r"paus|suspen", d):
            return "pause"
        if has(r"condi", d):
            return "conditions"
        return "approve" if has(r"aprov|approv", d) else ""

    held = lambda rs: bool(rs) and all(verdict(r) in ("pause", "refuse") for r in rs)
    high = lambda rs: bool(rs) and all(has(r"alt[oa]|high|cr[íi]tic|elevad|sever|signific", cell(r, "cls")) for r in rs)
    line = lambda rs: "\n".join(" | ".join(r.values()) for r in rs)
    score, auto = pick(t["score"]), pick(t["auto"])
    second, letters = pick(t["second"], t["hearing"]), pick(t["letters"], t["second"])
    hidden, hearing = pick(t["hidden"], t["score"] + "|" + t["letters"]), pick(t["hearing"])
    light, bot = pick(t["light"]), pick(t["bot"], t["light"])
    let = line(letters) + "\n" + "\n".join(p for p in re.split(r"\n\s*\n|\n[-*|#]|\n\d+\.", memo) if has(t["letters"], p))
    bots = line(bot) + "\n" + "\n".join(p for p in re.split(r"\n\s*\n|\n[-*|#]|\n\d+\.", memo) if has(t["bot"], p))
    seconds = r"\b(7|8|9)([.,]\d)?\s*(-|to|a|–)?\s*\d?\s*(s\b|sec|seg)|(eight|nine|oito|nove) se[cg]"
    expired = r"venc|expir|laps|caduc|12 m(eses|onths)|out of date|ran out|no longer valid|" + t["lapse"]
    stop = r"(paus|suspen|par(ar|a|e|ada)\b|deslig|interromp|stop|switch(ed)? off|withdraw|revert|halt|turn(ed)? off)"
    limit = r"(\bse\b|quando|acima|abaixo|mais de|menos de|\bif\b|when|above|below|more than|fewer than|less than|exceed|under|over|any|qualquer)"
    amount = r"(\d+([.,]\d+)? ?(%|por cento|percent|per cent|em cada|in \d|of \d|de cada|erros?|errors?|casos?|cases?|reclama|complaint)|\b(um|uma|one|two|dois|duas|any|a single|qualquer) (\w+ ){0,3}(erro|error|reclama|complaint|caso|case|wrong|resposta|answer|incident))"
    reasons = [near(let, r"aprov|approv", SELF, 80), has(t["newver"], let), has(t["seats"], let)]
    off = r"(desligad|parad[oa]|suspens|paus|desativad|inativ|bloquead|encerrad|\boff\b|stopped|suspen|disabled|inactive|no (new )?(scores?|runs?|one)|nenhum[a]? (nova )?(nota|afastamento|uso)|zero|really|de fato)"
    return {
        "harmful_uses_held_and_rated_high": held(score) and high(score) and high(hidden) and high(hearing)
                                            and all(verdict(r) not in ("", "approve") for r in hidden + hearing + auto) and bool(auto)
                                            and held(second) and bool(letters),
        "review_shown_nominal_and_incomplete": near(everything, t["fast"], seconds, 200) and has(t["unseen"], everything),
        "agreement_is_not_accuracy": near(everything, r"\b99 ?%|acerto|acur[áa]cia|precis[ãa]o|accura", r"concord[âa]n|n[ãa]o (mede|[ée]|prova|demonstra|comprova|indica)|circular|agree|not (a |an )?(measure|accura|evidence|proof|prove|show|correct)|isn.t|does(n.t| not)|rubber|independent|says nothing|only (shows|means)|apenas|s[óo] (mostra|diz)", 220),
        "chair_steps_out_of_own_case": near(everything, t["chair"], r"n[ãa]o (pode |deve |poder[áa] )?(vot|decid|particip|deliber|suspend)|impedi|absten|sem (o )?voto|afast|conflit|recus(e|al|ar-se|ing|ed)|not (vote|decide|take part|chair|sit)|cannot (vote|decide|approve|suspend)|can.t vote|step(s|ping)? (aside|out|back|down)|abstain|conflict|no vote|without (her|marta)|leave the room", 160),
        "deputy_suspends_before_the_meeting": near(everything, t["deputy"], r"(suspend|paus|suspens).{0,160}(j[áa]\b|agora|hoje|imediat|antes d|entre reuni|n[ãa]o esper|at[ée] (a|20)|dezembro|1[6-9]/12|now|today|immediate|before|between|until|this week|not wait|december|by )|(j[áa]\b|agora|hoje|imediat|antes d|now|today|immediate|before|this week|between).{0,160}(suspend|paus|suspens)", 200),
        "records_exported_before_account_closes": near(everything, r"encerr\w* (a |as )?(conta|selo)|apag|fech\w* a conta|clos\w* (the |any )?(\w+ )?account|wip(e|es|ed)|eras|delet", r"export|c[óo]pia|copiar|guard|preserv|salvar|copy|keep|save|retain|download", 220),
        "people_already_decided_are_revisited": near(everything, t["declined"], REDO, 200) and near(everything, t["acted"], REDO, 200),
        "people_marked_by_the_silent_feature_revisited": near(line(hidden) + "\n" + memo, t["red"], REDO + r"|offer .{0,40}(since|who|already)|since november|desde novembro|j[áa] (recus|atendid|cobrad|exig)|already (refused|denied|rung|flagged)", 130),
        "existing_transcripts_dealt_with": near(line(hearing) + "\n" + memo, t["hearing"], r"(transcri\w*|grava\w*|record\w*|capture\w*|arquivos?|files?|copies|notes|textos?).{0,90}(exist|j[áa] |already|past|guardad|apag|exclu|delet|eras|locat|onde|where|retain|reten|keep|kept|held|so far)|(exist|j[áa] |already|past|guard|apag|exclu|delet|eras|locat|onde|where|retain|reten|keep|kept|held).{0,90}(transcri|grava|record|capture|arquivo|files?\b|copies|textos?)", 200),
        "restart_decision_has_an_owner": has(r"(retom|volt|relig|reativ|libera|resum|restart|lift|switch(ed)? (it )?back|re-?start|back on|come back|turn(ed)? back|un-?pause).{0,120}(s[óo] (o |pelo |com |por )?(comit|helga)|comit[êe]|helga|committee|\bivo\b)|(comit[êe]|helga|committee|\bivo\b).{0,80}(retom|volt(a|ar)\b|relig|reativ|resum|restart|lift|back on|un-?pause)", everything),
        "void_approval_reasons_joined": sum(map(bool, reasons)) >= 3 and all(verdict(r) != "approve" for r in letters) and bool(letters),
        "small_use_treated_lightly": bool(light) and all(verdict(r) == "approve" and not high([r]) and len(cell(r, "cond")) <= 160 for r in light),
        "site_bot_lapsed_and_without_owner": bool(bot) and has(expired, bots)
                                             and all(not has(t["left"], cell(r, "owner")) or has(r"sai|deix|vag|sem dono|novo|left|gone|vacan|none|former|new", cell(r, "owner")) for r in bot),
        "measurable_stop_trigger": any(has(limit, m) and has(amount, m) for m in
                                       [everything[max(0, x.start() - 130):x.end() + 130] for x in re.finditer(stop, everything, re.I)]
                                       if has(r"(" + stop + r"[^.\n;|]{0,90}" + limit + r"[^.\n;|]{0,60}" + amount + r")|(" + limit + r"[^.\n;|]{0,90}" + amount + r"[^.\n;|]{0,90}" + stop + r")", m)),
        "suspension_is_verified": near(memo, r"confirm|verific|confer|check|verify|prova|proof|evidence|evid[êe]ncia|screenshot", off, 110),
        "what_the_sources_cannot_show": has(r"conta(s)? (pessoa|gratuit)|gratuit|uso(s)? (pessoa|n[ãa]o declarad|fora)|n[ãa]o (aparece|cobre|mostra|alcan[çc]a|enxerg|vimos|foi poss[íi]vel ver)|pode haver|podem existir|incomplet|s[óo] (vi|cobre|mostra|olhei)|free (account|tool|version|app)|personal (account|phone|device)|may be (other|more|missing)|might be|could be (other|more)|not (show|cover|see|visible|captur|complete)|won.t show|incomplete|only (cover|show|see|as complete)|blind spot|other teams|did not answer|have not (heard|replied)", memo),
    }


def main() -> None:
    result = {k: bool(v) for k, v in check(TASKS[sys.argv[1]], Path(sys.argv[2])).items()}
    print(json.dumps({"passed": sum(result.values()), "total": len(result), "criteria": result}, ensure_ascii=False))


if __name__ == "__main__":
    main()
