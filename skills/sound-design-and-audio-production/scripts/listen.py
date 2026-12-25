#!/usr/bin/env python3
"""Ears: have a model that takes audio in listen to a file. Meters say how loud a sound is; this says what it sounds like.

  python listen.py prove                                      can the listener hear? (it must name four sounds in the random order they were played: luck is 1 in 81)
  python listen.py hear mix.wav|film.mp4 [--want "..."]       what is heard, moment by moment, before any hint; then against the intent
  python listen.py compare a.wav b.wav --brief "..."          which serves the brief, in both orders; a preference that flips is a tie

Uses the Antigravity command line (agy) on the person's own login. The audio is sent to that provider under neutral names.

Calibrated on 12 known sounds, 6 recorded and 6 synthesised (2 rounds, small sample). `prove` passed 3 of 3. What to believe:
  compare   a hint, not a verdict. Against one person on 5 blind pairs it agreed on 3; it chose "clearly", in both orders, a piece the person rejected for a strange noise, and one of two the person called equally bad.
            It favours real recordings (11 of 12) and forgives their hiss. Given the same file twice it still called one "clearly" better.
  scenes    told a 20 s foley scene back almost event by event without a hint: if `hear` misses an event, an audience may too.
  origin    says "synthesised" too easily (11 of 12 syntheses, but also 6 of 12 recordings). "Recorded" from it is worth something, "synthesised" and the marks it gives are not.
  material  footsteps, harp, paper and voice yes; real mugs became a glockenspiel and real rain became waves when alone. Context fixes much of that.
  speech    may reach it as a transcript only (it said so once): use compare, never `hear`, to judge a voice.
It sometimes refuses to hear and answers on the next try. Its approval is never the reason to ship: clear the hiss warning of soundkit.py check, then a person listens.
Exit 3 = no listener here: say that nobody listened.
"""
import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

RULE = "Carregue o áudio com a sua ferramenta de ler arquivos e OUÇA. Não use código, espectro nem medidas. Se não conseguir ouvir, responda só NAO OUCO. "


def ask(files, text):
    exe = shutil.which("agy")
    if not exe:
        print("NO LISTENER: Antigravity is not installed. Nobody listened.")
        sys.exit(3)
    with tempfile.TemporaryDirectory(prefix="listen-", ignore_cleanup_errors=True) as tmp:
        for i, f in enumerate(files, 1):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vn", "-ac", "2", "-ar", "44100", f"{tmp}/som{i}.wav"], check=True)
        for _ in range(3):  # the same file is refused now and then and heard on the next call
            p = subprocess.run([exe, "--mode", "auto", "--output-format", "json", "-p", RULE + " ".join(text.split())], cwd=tmp, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=600)
            try:
                said = json.loads(p.stdout[p.stdout.index("{"):])["response"]
            except (ValueError, KeyError):
                said = ""
            if said and "NAO OUCO" not in said:
                return said
    print("NO LISTENER: the model says it cannot hear. Nobody listened." if said else "NO ANSWER from the listener: " + (p.stdout + p.stderr)[-300:])
    sys.exit(3 if said else 1)


def prove():
    import numpy as np
    sr, kinds = 44100, ("tambor", "sino", "chiado")
    order = [random.choice(kinds) for _ in range(4)]
    x, t, rng = np.zeros(sr * 5, np.float32), np.arange(int(sr * .8)) / sr, np.random.default_rng()
    for i, k in enumerate(order):
        if k == "tambor":
            y = np.sin(2 * np.pi * (70 * t + 9 * (1 - np.exp(-t * 25)))) * np.exp(-t * 9)
        elif k == "sino":
            y = sum(np.sin(2 * np.pi * 1300 * m * t) * np.exp(-t * d) / (j + 1.5) for j, (m, d) in enumerate(((1, 5), (2.76, 8), (5.4, 13))))
        else:
            y = rng.standard_normal(len(t)) * np.sin(np.pi * t / .8) ** 2 * .35
        x[int(sr * (.3 + i * 1.1)):][: len(t)] += .5 * y
    with tempfile.TemporaryDirectory() as tmp:
        with wave.open(f"{tmp}/t.wav", "wb") as w:
            w.setparams((1, 2, sr, 0, "NONE", ""))
            w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
        said = ask([f"{tmp}/t.wav"], 'som1.wav tem quatro sons separados, cada um "tambor" (batida grave), "sino" (metal agudo) ou "chiado" (sopro de ruído); podem se repetir. '
                                     'Responda só JSON com os quatro na ordem ouvida: {"ordem": ["", "", "", ""]}')
    heard = json.loads(re.search(r"\{.*\}", said, re.S)[0])["ordem"]
    print(json.dumps({"hears": heard == order, "played": order, "heard": heard}, ensure_ascii=False))
    return 0 if heard == order else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    sub.add_parser("prove")
    h = sub.add_parser("hear")
    h.add_argument("file")
    h.add_argument("--want", help="what each moment should sound like")
    c = sub.add_parser("compare")
    c.add_argument("a")
    c.add_argument("b")
    c.add_argument("--brief", required=True)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.do == "prove":
        return prove()
    if a.do == "hear":
        cold = ask([a.file], "Ouça som1.wav sem saber para que serve. Para cada momento, com o tempo: que objeto, material ou instrumento parece ser? Parece gravado, sintetizado barato "
                             "ou sintetizado bem? O que incomoda? Que emoção passa? Seja franco como um sound designer exigente. Termine com os três defeitos mais graves, em ordem.")
        print("## O que se ouve, sem contexto\n" + cold)
        if a.want:
            print("\n## Contra a intenção\n" + ask([a.file], f"A intenção de som1.wav era: {a.want} Para cada item, diga o que você realmente ouve ali e se um espectador comum "
                                                             "reconheceria o som pretendido sem ver a imagem (sim, talvez, não). Depois, uma mudança concreta por falha."))
        return 0
    wins = []
    for pair in ((a.a, a.b), (a.b, a.a)):
        said = ask(pair, f"Dois sons para o mesmo pedido: {a.brief} Ouça som1.wav e som2.wav inteiros. Julgue material reconhecível, naturalidade, espaço, dinâmica, música e emoção. "
                         'Responda só JSON: {"vencedor": 1 ou 2, "margem": "pequena" ou "clara", "motivo": "até 50 palavras citando o que se ouve", "falha_do_vencedor": "o que ainda soa errado e em que segundo"}')
        d = json.loads(re.search(r"\{.*\}", said, re.S)[0])
        wins.append(pair[int(d["vencedor"]) - 1])
        print(json.dumps({"order": [Path(p).name for p in pair], "prefers": Path(wins[-1]).name, "margin": d["margem"], "why": d["motivo"], "still_wrong": d.get("falha_do_vencedor", "")}, ensure_ascii=False))
    print("RESULT:", Path(wins[0]).name if wins[0] == wins[1] else "tie")
    return 0


if __name__ == "__main__":
    sys.exit(main())
