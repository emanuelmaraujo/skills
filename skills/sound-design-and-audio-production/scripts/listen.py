#!/usr/bin/env python3
"""Ears: have a model that takes audio in listen to a file. Meters say how loud a sound is; this says what it sounds like.

  python listen.py prove                                      can the listener hear? (random hits it was not told about; its count may be off by one)
  python listen.py hear mix.wav|film.mp4 [--want "..."]       what is heard, moment by moment, before any hint; then against the intent
  python listen.py compare a.wav b.wav --brief "..."          which serves the brief, in both orders; a preference that flips is a tie

Uses the Antigravity command line (agy) on the person's own login. The audio is sent to that provider. Files get neutral names, so the name gives
nothing away. The report is one listener's opinion: good for finding a sound that reads as something else, not an approval. A person still listens
before release. Exit 3 = no listener here: say that nobody listened.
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
        p = subprocess.run([exe, "--mode", "auto", "--output-format", "json", "-p", RULE + " ".join(text.split())], cwd=tmp, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600)
    try:
        said = json.loads(p.stdout[p.stdout.index("{"):])["response"]
    except (ValueError, KeyError):
        print("NO ANSWER from the listener:", (p.stdout + p.stderr)[-300:])
        sys.exit(1)
    if "NAO OUCO" in said:
        print("NO LISTENER: the model says it cannot hear. Nobody listened.")
        sys.exit(3)
    return said


def prove():
    import numpy as np
    sr, n, up = 44100, random.randint(3, 8), random.random() < .5
    x = np.zeros(sr * (n + 1), np.float32)
    for i in range(n):
        f = 300 * 1.22 ** (i if up else n - i)
        t = np.arange(sr // 2) / sr
        x[int(sr * (i + .4)):][: len(t)] += .4 * np.sin(2 * np.pi * f * t) * np.exp(-t * 9)
    with tempfile.TemporaryDirectory() as tmp:
        with wave.open(f"{tmp}/t.wav", "wb") as w:
            w.setparams((1, 2, sr, 0, "NONE", ""))
            w.writeframes((x * 32767).astype("<i2").tobytes())
        said = ask([f"{tmp}/t.wav"], 'Quantos toques há em som1.wav, e eles vão ficando mais agudos ou mais graves? Responda só JSON: {"toques": 0, "direcao": "agudo" ou "grave"}')
    d = json.loads(re.search(r"\{.*\}", said, re.S)[0])
    ok = abs(d["toques"] - n) <= 1 and d["direcao"].startswith("agudo" if up else "grave")
    print(json.dumps({"hears": ok, "played": [n, "agudo" if up else "grave"], "heard": d}))
    return 0 if ok else 1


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
                         'Responda só JSON: {"vencedor": 1 ou 2, "margem": "pequena" ou "clara", "motivo": "até 50 palavras citando o que se ouve"}')
        d = json.loads(re.search(r"\{.*\}", said, re.S)[0])
        wins.append(pair[int(d["vencedor"]) - 1])
        print(json.dumps({"order": [Path(p).name for p in pair], "prefers": Path(wins[-1]).name, "margin": d["margem"], "why": d["motivo"]}, ensure_ascii=False))
    print("RESULT:", Path(wins[0]).name if wins[0] == wins[1] else "tie")
    return 0


if __name__ == "__main__":
    sys.exit(main())
