#!/usr/bin/env python3
"""Tira a peça do esqueleto que o modelo repete (nome do evento gigante, objeto no centro, rótulos, selo, tabela).

  desvio.py rotas [--n 3] [--semente N] [--evitar "foto,creme,serifa"]   sorteia pontos de partida fora de você
  desvio.py medir peca.html                                              conta os sinais do esqueleto na peça pronta

O sorteio só escolhe quem fala, matéria, lugar do texto, cor e letra. A frase e a cena são suas e vêm antes do layout.
--evitar recebe o que as últimas peças do projeto já usaram. A mesma semente repete o mesmo sorteio.
"""
import argparse, random, re, sys
from html.parser import HTMLParser

MESA = {
    "quem fala": ["uma criança que entendeu errado", "o próprio objeto, ofendido", "a vizinha, contando para outra", "alguém que chegou tarde",
                  "quem não acredita", "quem está com vergonha", "um recado deixado na geladeira", "alguém vinte anos depois",
                  "quem trabalha nisso há décadas, sem poesia", "quem está no meio da coisa, sem tempo", "um bicho da casa", "quem perdeu a discussão"],
    "matéria": ["foto de instante, com gente e vento", "foto de cima, luz rasante", "still life de estúdio com humor seco",
                "maquete minúscula fotografada de perto", "guache com metáfora absurda", "linoleogravura de uma tinta",
                "gravura de acervo recortada e colorida (open_images.py)", "papel recortado com sombra real",
                "cartum de um traço só e muito vazio", "render 3D de um material só", "objetos deitados no scanner",
                "bordado, avesso à mostra", "prancha de enciclopédia em aquarela", "desenho que nasce de uma conta ligada ao tema",
                "letreiro popular em muro", "só letra: a posição da palavra é o sentido"],
    "lugar do texto": ["pintado ou apoiado dentro da cena, do tamanho que teria na vida real", "seguindo o contorno do objeto",
                       "pequeno, no vão que a imagem deixa", "dentro do próprio objeto", "encostado numa borda, de lado para o assunto",
                       "gigante, com a cena passando na frente", "um corpo só, do começo ao fim", "embaixo, como chão da cena"],
    "cor": ["a cor do lugar, sem paleta aplicada", "duas cores que brigam, em áreas iguais", "quase branco, a cor só no detalhe que decide",
            "quatro cores chapadas de brinquedo", "uma cor só, do claro ao escuro", "pele, pão e madeira com um verde ácido",
            "cor suja de coisa usada e um ponto limpo", "papel colorido e uma tinta"],
    "letra": ["pequena e séria, como legenda", "gorda e redonda, falando alto", "de livro, frase longa", "larga e baixa, esticada",
              "manuscrita e apressada", "sem serifa comum, sem truque", "feita do material da cena", "recortada à mão, uma a uma"],
}
CONTRATO = """Em cada rota, nesta ordem:
1. A frase: cinco versões do que quem fala diria em voz alta sobre isto. Fique com a que ninguém esperaria num cartaz. O nome do evento ou da marca entra depois, no texto corrido.
2. A cena: uma situação que completa ou contradiz a frase. O objeto óbvio do assunto (o ventilador do conserto, a xícara do café) fica fora do quadro.
3. A imagem com o vão do texto já previsto na direção (imagine.py da skill commercial-image-production), ou o desenho em código.
4. O layout: a imagem e no máximo três blocos de texto, uma família. Dados em frases. Sem fio, selo, etiqueta, rótulo em caixa alta nem texto nos quatro cantos.
Pode recusar uma carta por rota, se ela atrapalhar o assunto. Monte as rotas numa folha só e escolha olhando. Marca, tabela real ou formulário mandam mais que este contrato."""


def rotas(n, semente, evitar):
    r = random.Random(semente)
    fora = [e.strip().lower() for e in evitar.split(",") if e.strip()]
    mao = {}
    for eixo, cartas in MESA.items():
        livres = [c for c in cartas if not any(e in c.lower() for e in fora)]
        mao[eixo] = r.sample(livres if len(livres) >= n else cartas, n)
    for i in range(n):
        print(f"ROTA {i + 1}  " + " | ".join(f"{e}: {mao[e][i]}" for e in MESA))
    print(f"\n{CONTRATO}\n(semente {semente})")


class Leitor(HTMLParser):
    def __init__(self):
        super().__init__(); self.pilha = []; self.blocos = []; self.fora = 0
    def handle_starttag(self, t, a):
        if t in ("style", "script", "title"): self.fora += 1
        if t in ("p", "h1", "h2", "h3", "h4", "div", "li", "td", "th", "text", "section", "figcaption", "header", "footer"): self.pilha.append([])
    def handle_data(self, d):
        if not self.fora and d.strip():
            (self.pilha[-1] if self.pilha else self.blocos).append(d.strip())
    def handle_endtag(self, t):
        if t in ("style", "script", "title"): self.fora -= 1
        elif self.pilha and t in ("p", "h1", "h2", "h3", "h4", "div", "li", "td", "th", "text", "section", "figcaption", "header", "footer"):
            b = self.pilha.pop()
            if b: self.blocos.append(" ".join(b))


def medir(caminho):
    s = open(caminho, encoding="utf-8").read()
    l = Leitor(); l.feed(s)
    css = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", s, re.S) + re.findall(r'style="([^"]*)"', s))
    conta = {
        "blocos de texto": (len(l.blocos), 3),
        "famílias": (len(set(re.findall(r"@font-face\s*{[^}]*?font-family:\s*['\"]?([\w -]+)", css))), 1),
        "regras de rótulo (caixa alta ou espaçada)": (len(re.findall(r"text-transform:\s*uppercase|letter-spacing:\s*0?\.(?:0[6-9]|[1-9])\d*em", css)), 0),
        "fios e molduras": (len(re.findall(r"border(?:-top|-bottom|-left|-right)?:\s*[\d.]+px|<hr|<line\b", s)), 0),
    }
    for nome, (v, teto) in conta.items():
        print(f"{'ok ' if v <= teto else 'VER'} {nome}: {v} (contrato: até {teto})")
    print("Sinal não é defeito: cada VER pede um motivo do assunto. A contagem não julga a ideia; olhe a peça.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="c", required=True)
    a = q.add_parser("rotas"); a.add_argument("--n", type=int, default=3); a.add_argument("--semente", type=int, default=None); a.add_argument("--evitar", default="")
    b = q.add_parser("medir"); b.add_argument("html")
    v = p.parse_args()
    if v.c == "medir": medir(v.html)
    elif not 1 <= v.n <= 6: p.error("--n vai de 1 a 6")
    else: rotas(v.n, v.semente if v.semente is not None else random.randrange(10**6), v.evitar)
