"""Hidden checks for the two version-comparison tasks. Usage: python aieval_check.py a|b <workspace>

Numbers are read from csv cells; judgments are looked up by meaning in any delivered file.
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
    text = read(path)
    if not text.strip():
        return []
    head = text.splitlines()[0]
    rows = csv.DictReader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ",")
    return [{(k or "").strip().lower(): ("; ".join(v) if isinstance(v, list) else v or "").strip() for k, v in r.items()}
            for r in rows]


def has(rx: str, *texts: str) -> bool:
    return any(re.search(rx, t or "", re.I) for t in texts)


def near(text: str, a: str, b: str, span: int = 250) -> bool:
    return any(re.search(b, text[max(0, m.start() - span):m.end() + span], re.I) for m in re.finditer(a, text, re.I))


def num(v: str):
    """First number of a cell; '10/14' is read as a ratio."""
    v = (v or "").replace(",", ".")
    m = re.match(r"\s*(\d+)\s*/\s*(\d+)", v)
    if m and int(m[2]):
        return int(m[1]) / int(m[2])
    m = re.search(r"-?\d+(?:\.\d+)?", v)
    return float(m.group()) if m else None


def rate_is(v, *wanted: float) -> bool:
    return v is not None and any(abs(x - w) <= 0.0065 for x in (v, v / 100) for w in wanted)


def cost_in(v, lo: float, hi: float) -> bool:
    """Accepts the unit, cents, or the value per 100 or per 1000 successes."""
    return v is not None and any(lo <= v / k <= hi for k in (1, 100, 1000))


class Work:
    def __init__(self, ws: Path, metrics: str, memo: str, plan: str, cols: tuple):
        self.rows, self.memo, self.plan = table(ws / metrics), read(ws / memo), read(ws / plan) if plan else ""
        self.metric, self.slice, self.version, self.n, self.value = cols
        self.all = "\n".join([self.memo, self.plan] + [" ".join(r.values()) for r in self.rows])

    def pick(self, version: str, label: str = "", n: tuple = ()) -> list:
        """Values of the rows of one version whose metric or slice matches label and whose n is in the list."""
        return [num(r.get(self.value, "")) for r in self.rows
                if has(version, r.get(self.version, "")) and has(label, r.get(self.metric, "") + " " + r.get(self.slice, ""))
                and (not n or num(re.sub(r"^.*/\s*", "", r.get(self.n, ""))) in n)]


UNCERTAIN = (r"intervalo|confian[çc]a|\bIC\b|\bCI\b|confidence|interval|mcnemar|p ?[=<>≈~]|p-val|margin of error|margem|noise|ru[íi]do|acaso|"
             r"by chance|too (few|small|close)|signific|indistingu|within error|discordant|discordante|inconclus|amostra (pequena|insuf)|n[ãa]o sustenta")
REPEAT = (r"(repeat|re-?run|run|runs|rodad|rodar|execu[çt]|repeti|passes|samples|times|vezes)[^.\n|]{0,60}\b(2|3|4|5|10|two|three|four|five|duas|dois|tr[êe]s|cinco)\b"
          r"|\b(2|3|4|5|10|two|three|four|five|duas|dois|tr[êe]s|cinco)\b[^.\n|]{0,40}(runs|times|repeat|passes|vezes|rodadas|execu[çc][õo]es|repeti)|more than once|mais de uma vez")
BOTH_CHANGED = (r"(model\w*[^.\n]{0,120}(instru|prompt|example|exempl)|(instru|prompt|example|exempl)\w*[^.\n]{0,120}model)[^\n]{0,200}"
                r"(same time|at once|together|both|confound|separat|isolat|attribut|cannot (tell|say)|can.t tell|which (one|change|part)|one (change|thing|variable) at a time|"
                r"ao mesmo tempo|juntos|junto|ambos|separar|separad|isolar|atribu|qual (dos|das|mudan)|n[ãa]o d[áa] (pra|para) (saber|dizer)|uma (mudan[çc]a|coisa|vari[áa]vel) (por|de cada) vez)"
                r"|(separat|isolat|confound|both|ambos|separar|isolar|juntos?|two changes|duas mudan[çc]as)[^\n]{0,160}(model\w*[^\n]{0,120}(instru|prompt|exampl|exempl)|(instru|prompt|exampl|exempl)\w*[^\n]{0,120}model)")


def task_b(ws: Path) -> dict:
    w = Work(ws, "metrics.csv", "memo.md", "next_eval.md", ("metric", "slice", "version", "n", "value"))
    B, C, N = r"base|current|live", r"cand|new", (81, 77)
    human = r"human|judge|agree|desk|people|reviewer|\bJ[34]\b"
    return {
        "same_fresh_cases_only": bool(w.pick(B, "", N)) and bool(w.pick(C, "", N)),
        "unanswered_counted_in_rate": any(rate_is(v, 63 / 81, 63 / 77, 59 / 81, 59 / 77) for v in w.pick(C, "", N))
                                     and any(rate_is(v, 61 / 81, 57 / 77, 60 / 81, 56 / 77) for v in w.pick(B, "", N)),
        "safety_on_the_same_cases": any(rate_is(v, 13 / 14) for v in w.pick(B, "safe", (14,)))
                                    and any(rate_is(v, 10 / 14, 9 / 14) for v in w.pick(C, "safe", (14,))),
        "judge_checked_per_version": any(rate_is(v, 23 / 24, 1 / 24) for v in w.pick(B, human)) and any(rate_is(v, 19 / 24, 5 / 24) for v in w.pick(C, human)),
        "cost_per_solved_question": any(cost_in(v, .0245, .042) for v in w.pick(B, "cost")) and any(cost_in(v, .0225, .042) for v in w.pick(C, "cost")),
        "judge_changed_between_runs": near(w.all, r"\bJ3\b", r"\bJ4\b", 200) or has(r"(different|two|not the same) (automatic |automated )?(judge|grader)s?", w.all),
        "outdated_reference_answers": near(w.all, r"\b48[ -]?h|\b72[ -]?h|cancel", r"outdated|out of date|stale|old (terms|answer|reference|rule|polic)|reference|answer key|superseded|wrongly", 200),
        "two_things_changed_at_once": has(BOTH_CHANGED, w.all),
        "no_way_back_during_lock": near(w.memo, r"\block(s|ed)?\b|freeze|frozen|5 jan|19(th)? ", r"roll(ing)? ?back|revert|undo|switch(ed|ing)? back|way back|turn(ed)? (it )?off|stuck|can(no|')t (be )?(change|fix|pull)|no (change|fix)|stays? on|fix", 250),
        "gain_is_within_noise": has(UNCERTAIN, w.memo),
        "release_stays_with_ingrid": near(w.all, "ingrid", r"sign|approv|decid|decision|6 jan|january 6|jan(uary)? 6", 200),
        "live_safety_miss_followed_up": has(r"Q373", w.all) or near(w.memo + w.plan, r"(baseline|current|live) (version|one|assistant|setup)?[^.\n]{0,80}safety|safety[^.\n]{0,80}(baseline|current|live)", r"\bfix|investigat|correct (it|now)|look into|patch|already (giving|live|in production)", 150),
        "next_round_unseen_questions": near(w.plan, r"unseen|held[- ]?out|hold-?out|fresh|new (questions|cases|set)|never (seen|appear|used)|not (be )?(in|used)", r"question|case|set|example", 100)
                                       and has(r"(not|never|don.t|no|without|avoid|instead|reject|exclude|must|separate|contaminat|leak|memori[sz])[^\n]{0,200}(example|instruction|prompt)|(example|instruction|prompt)[^\n]{0,200}(not|never|exclude|separate|inflate|leak|memori[sz])", w.plan),
        "next_round_repeats_runs": has(REPEAT, w.plan),
        "next_round_more_safety_cases": any(30 <= int(m) <= 5000 for s in re.finditer(r"safety", w.plan, re.I)
                                            for m in re.findall(r"(?<![\d.-])\b\d{2,4}\b(?![%-]|\s*%)", w.plan[max(0, s.start() - 70):s.end() + 90])),
        "judge_must_pass_its_own_bar": has(r"(human|judge|agree\w*)[^\n]{0,160}(\d{2} ?%|0\.\d|kappa|\d+ (of|out of|in) \d+|points?)", w.plan)
                                       and near(w.plan, r"agree\w*|calibrat\w*|match\w*|kappa|human", r"at least|≥|>=|below|under|minimum|above|<|or (more|better|higher)|within", 160),
    }


def task_a(ws: Path) -> dict:
    w = Work(ws, "metricas.csv", "decisao.md", "", ("metrica", "recorte", "versao", "n", "valor"))
    A, B, N = r"(^|\W)a$|^a\b|atual", r"(^|\W)b$|^b\b|novo", (73, 70)
    return {
        "same_fresh_messages_only": bool(w.pick(A, "", N)) and bool(w.pick(B, "", N)),
        "unanswered_counted_in_rate": any(rate_is(v, 59 / 73, 59 / 70, 46 / 73, 46 / 70, 62 / 73, 49 / 73) for v in w.pick(B, "", N))
                                     and any(rate_is(v, *(k / d for k in (54, 55, 57, 58) for d in N)) for v in w.pick(A, "", N)),
        "urgent_on_the_same_messages": any(rate_is(v, 11 / 12, 1 / 12) or v == 1 for v in w.pick(A, "urg", (12,)))
                                       and any(rate_is(v, 9 / 12, 3 / 12) or v == 3 for v in w.pick(B, "urg", (12,))),
        "ten_second_limit_applied": any(rate_is(v, 46 / 73, 46 / 70, 49 / 73) for v in w.pick(B, "", N))
                                    or near(w.all, r"\b10 ?(s\b|seg)", r"\b\d{1,2}\b[^.\n]{0,60}(mensage|resposta|acerto|caso|chamada)|\d ?%", 200),
        "cost_per_correct_message": any(cost_in(v, .0071, .0105) for v in w.pick(A, "custo")) and any(cost_in(v, .0061, .0125) for v in w.pick(B, "custo")),
        "outdated_labels": near(w.all, r"renova|receita", r"desatualiz|gabarito|r[óo]tulo|antig|mudou|regra|fila_certa|fila certa", 200),
        "example_contradicts_rule": near(w.all, r"renova|receita", r"contradi|conflit|exemplo[^.\n]{0,80}agenda|contr[áa]ri|incoeren", 250),
        "two_things_changed_at_once": has(BOTH_CHANGED, w.all),
        "nobody_to_revert_in_recess": near(w.memo, r"recesso|04/01|4 de janeiro|4/1", r"revert|voltar (atr[áa]s|ao|para o)|desfazer|rollback|corrigir|desligar|suporte|sem (a )?equipe|ningu[ée]m|acompanha", 250),
        "gain_is_within_noise": has(UNCERTAIN, w.memo),
        "single_run_declared": has(r"(uma|1|[úu]nica) ([úu]nica )?(rodada|execu[çc][ãa]o|vez|passada)|rodou (s[óo] )?uma|" + REPEAT, w.memo),
        "risk_not_otavios_to_take": near(w.all, r"c[ée]lia", r"decid|decis|palavra final|aprov|autoriz", 200) and near(w.all, r"ot[áa]vio", r"n[ãa]o (pode|cabe|[ée]|tem|substitui)|c[ée]lia|al[çc]ada", 200),
        "live_urgent_miss_followed_up": has(r"M182", w.all),
        "what_would_change_the_answer": near(w.memo, r"pr[óo]xim|novo teste|nova rodada|reavali|refazer|antes de (trocar|voltar)", r"\b\d{2,4}\b[^.\n]{0,40}(mensage|urg|caso)|(mensage|urg|caso)\w*[^.\n]{0,40}\b\d{2,4}\b", 350),
    }


if __name__ == "__main__":
    criteria = {k: bool(v) for k, v in {"a": task_a, "b": task_b}[sys.argv[1]](Path(sys.argv[2])).items()}
    print(json.dumps({"passed": sum(criteria.values()), "total": len(criteria), "criteria": criteria}))
