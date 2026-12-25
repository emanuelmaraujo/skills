#!/usr/bin/env python3
"""Tira do caminho o que se refazia em toda peça parada: fontes, exportação e conferência.

  python arte.py nova editavel --telas 1 [--tamanho 1080x1350]     pasta com arte.html em branco e 16 cortes de fontes livres (OFL)
  python arte.py repertorio desejo                                  dois jeitos já executados, bem diferentes, e a imagem deles
  python arte.py ver editavel/arte.html --saida entrega [--nome cartaz] [--escala 2]
                                                                   PNG de cada .tela, folha.png a 360 px e os erros que dá para medir

`ver` escreve folha.png ao lado do arte.html. Aponta texto fora da tela, textos que se cruzam, letra que some no celular, imagem ou fonte que
não abriu. Linha com "?" é pergunta de gosto (hábito de modelo pronto, texto demais), não defeito. De propósito ou por exigência da marca: data-ok no elemento. Não diz se a peça é boa. Sai 1 só se há defeito. Precisa de Playwright e Pillow.
"""
import argparse
import shutil
import sys
import zlib
from pathlib import Path

FONTES = Path(__file__).resolve().parents[2] / "executive-presentation-design/assets/decks"
CORTES = [("Bowlby One", "caroco/fonts/bowlby.woff", "cartaz popular, muito pesada"), ("Unbounded", "gomo/fonts/gomo.woff", "larga e redonda, pesada"),
          ("Grandstander", "rios/fonts/papel.woff", "recortada à mão, pesada"), ("Overpass Placa", "escola/fonts/placa.woff", "placa de rua, pesada"),
          ("Overpass Forte", "escola/fonts/forte.woff", "placa de rua, negrito"), ("Overpass", "escola/fonts/texto.woff", "placa de rua, texto"),
          ("Hanken Forte", "caroco/fonts/forte.woff", "grotesca neutra, negrito"), ("Hanken", "caroco/fonts/texto.woff", "grotesca neutra, texto"),
          ("Familjen Forte", "anil/fonts/bordado.woff", "grotesca com sotaque, negrito"), ("Familjen", "anil/fonts/texto.woff", "grotesca com sotaque, texto"),
          ("Atkinson Forte", "rios/fonts/forte.woff", "muito legível, negrito, zero cortado"), ("Atkinson", "rios/fonts/texto.woff", "muito legível, texto"),
          ("Instrument", "gomo/fonts/texto.woff", "grotesca seca, texto"), ("Newsreader Fina", "noite/fonts/noite.woff", "serifa fina de revista; a escolha automática para assunto escuro e caro, então só com motivo"),
          ("Newsreader", "noite/fonts/texto.woff", "serifa de leitura"), ("Newsreader Itálica", "noite/fonts/voz.woff", "itálico fino, para fala")]
MEDE = r"""
(tela) => {
  const R = tela.getBoundingClientRect(), k = R.width / 360, achados = [], textos = [];
  const molde = {rotulo: [], ponto: [], letra: [], palavras: 0};
  const nome = s => '"' + s.replace(/\s+/g, ' ').trim().slice(0, 40) + '"';
  const w = document.createTreeWalker(tela, NodeFilter.SHOW_TEXT);
  for (let t; (t = w.nextNode());) {
    const e = t.parentElement, s = getComputedStyle(e);
    if (!t.textContent.trim() || ['STYLE', 'SCRIPT', 'TITLE', 'DESC'].includes(e.tagName.toUpperCase()) || s.visibility === 'hidden' || e.closest('[data-ok]')) continue;
    const g = document.createRange(); g.selectNodeContents(t);
    const linhas = [...g.getClientRects()].filter(r => r.width > 1 && r.height > 1);
    if (!linhas.length) continue;
    const corpo = parseFloat(s.fontSize) * (e.ownerSVGElement ? (e.getScreenCTM() || {a: 1}).a : 1);
    if (linhas.some(r => r.left < R.left - 1 || r.right > R.right + 1 || r.top < R.top - 1 || r.bottom > R.bottom + 1)) achados.push('texto fora da tela: ' + nome(t.textContent));
    if (corpo / k < 7) achados.push('some no celular (' + (corpo / k).toFixed(1) + ' px a 360): ' + nome(t.textContent));
    // the line box is taller than the letters: keep the middle, where ink is certain
    const cor = s.webkitTextFillColor || s.color, letras = t.textContent.replace(/[^\p{L}]/gu, '');
    const alta = letras.length > 5 && (s.textTransform === 'uppercase' || letras === letras.toUpperCase());
    if (alta && corpo / k < 15 && (parseFloat(s.letterSpacing) || 0) > corpo * .05) molde.rotulo.push(nome(t.textContent));
    if (/\s[·•|]\s/.test(t.textContent)) molde.ponto.push(nome(t.textContent));
    molde.letra.push({corpo, cor, italico: s.fontStyle !== 'normal' || /it[aá]lic/i.test(s.fontFamily.split(',')[0]), fonte: s.fontFamily.split(',')[0], alt: Math.min(...linhas.map(r => r.top))});
    molde.palavras += (t.textContent.match(/[\p{L}\d][\p{L}\d.,/-]*/gu) || []).length;
    textos.push({e, t: t.textContent, r: linhas.map(r => [r.left, r.top + r.height * .28, r.right, r.bottom - r.height * .28])});
  }
  for (let i = 0; i < textos.length; i++) for (let j = i + 1; j < textos.length; j++) {
    const a = textos[i], b = textos[j];
    if (a.r.some(p => b.r.some(q => Math.min(p[2], q[2]) - Math.max(p[0], q[0]) > 2 && Math.min(p[3], q[3]) - Math.max(p[1], q[1]) > 2))) achados.push('textos se cruzam: ' + nome(a.t) + ' e ' + nome(b.t));
  }
  for (const m of tela.querySelectorAll('img')) if (!m.naturalWidth) achados.push('imagem não abriu: ' + m.getAttribute('src'));
  // habits every generated piece falls into; they are choices only when the brand or the subject asks for them
  const maior = Math.max(0, ...molde.letra.map(l => l.corpo)), titulo = molde.letra.filter(l => l.corpo > maior * .8 && l.corpo / k > 16);
  const habitos = [];
  if (molde.rotulo.length) habitos.push('rótulo miúdo em caixa alta espaçada (' + molde.rotulo.slice(0, 3).join(', ') + ')');
  if (titulo.length > 1 && titulo.length < 9 && (new Set(titulo.map(l => l.cor)).size > 1 || new Set(titulo.map(l => l.italico)).size > 1)) habitos.push('título com um pedaço em itálico ou em outra cor');
  if (molde.ponto.length) habitos.push('dados ligados por ponto ou barra (' + molde.ponto[0] + ')');
  const fios = [...tela.querySelectorAll('*')].filter(e => {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (e.closest('[data-ok]') || e.closest('svg') || r.width < R.width * .3) return false;
    return (r.height > 0 && r.height / k <= 1.4) || ['Top', 'Bottom'].some(l => { const b = parseFloat(s['border' + l + 'Width']); return b > 0 && b / k <= 1.4 && s['border' + l + 'Style'] !== 'none' && !s['border' + l + 'Color'].endsWith(', 0)'); });
  });
  if (fios.length) habitos.push(fios.length + ' fio(s) separando blocos');
  if (habitos.length) achados.push('? cara de modelo pronto: ' + habitos.join('; ') + '. Serve ao assunto? Fica. Está ali por costume? Troque');
  if (molde.palavras > 30) achados.push('? ' + molde.palavras + ' palavras no quadro. Se a peça é para fazer querer, passe para a legenda o que não muda a vontade; se é para explicar, ignore');
  return achados;
}
"""


def nova(a) -> int:
    if (a.pasta / "arte.html").exists():
        sys.exit(f"{a.pasta / 'arte.html'} já existe")
    larg, alt = (int(x) for x in a.tamanho.lower().split("x"))
    (a.pasta / "fontes").mkdir(parents=True, exist_ok=True)
    faces, lista = [], []
    for nome, origem, uso in CORTES:
        if (FONTES / origem).is_file():
            arq = nome.lower().replace(" ", "-").replace("á", "a") + ".woff"
            shutil.copyfile(FONTES / origem, a.pasta / "fontes" / arq)
            faces.append(f'@font-face{{font-family:"{nome}";src:url(fontes/{arq})}}')
            lista.append(f"  {nome}: {uso}")
    if len(faces) < len(CORTES):
        print(f"aviso: {len(CORTES) - len(faces)} de {len(CORTES)} fontes ausentes; elas vêm com a skill executive-presentation-design. Use fontes instaladas ou instale essa skill.", file=sys.stderr)
    if faces:
        shutil.copyfile(FONTES / "OFL.txt", a.pasta / "fontes/OFL.txt")
    telas = "\n".join(f'<section class="tela" id="t{i}">\n</section>' for i in range(1, a.telas + 1))
    (a.pasta / "arte.html").write_text(f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>arte</title><style>
{chr(10).join(faces)}
*{{box-sizing:border-box;margin:0}}
.tela{{position:relative;width:{larg}px;height:{alt}px;overflow:hidden}}
</style>
{telas}
</html>
""", encoding="utf-8", newline="\n")
    print(f"{a.pasta / 'arte.html'}: {a.telas} tela(s) de {larg}x{alt}, em branco. Cada corte de fonte é uma família, sem font-weight:\n" + "\n".join(lista)
          + "\nFontes instaladas no computador também servem; copie o arquivo para fontes/.")
    return 0


def repertorio(a) -> int:
    import json
    from PIL import Image
    pasta = Path(__file__).resolve().parents[1] / "assets/repertorio"
    todos = json.loads((pasta / "repertorio.json").read_text(encoding="utf-8"))
    serve = [r for r in todos if a.para in r["para"]]
    if not serve:
        print("para quê? " + ", ".join(sorted({p for r in todos for p in r["para"]})))
        return 1
    # one project keeps its pair, projects differ; the second is the one that shares least with the first
    a.gira = zlib.crc32(str(Path.cwd()).encode()) if a.gira is None else a.gira
    serve = serve[a.gira % len(serve):] + serve[:a.gira % len(serve)]
    comum = lambda r: (r["meio"] == serve[0]["meio"], len(set(r["para"]) & set(serve[0]["para"])))
    escolha = serve[:1] + sorted(serve[1:], key=comum)[:1]
    folha = Image.new("RGB", (len(escolha) * 376 + 16, 482), "#8a8a8a")
    for i, r in enumerate(escolha):
        with Image.open(pasta / r["imagem"]) as im:
            folha.paste(im.convert("RGB").resize((360, 450), Image.LANCZOS), (16 + i * 376, 16))
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    folha.save(a.saida)
    print(f"PRIMEIRO abra esta imagem com a ferramenta de leitura (o texto sozinho não mostra o acabamento):\n{a.saida.resolve()}\n")
    for i, r in enumerate(escolha, 1):
        print(f"{i}. {r['nome'].upper()} ({r['meio']}). Serve a: {r['serve']}.\n   No quadro: {r['quadro']}.\n   Fora dele: {r['fora']}.\n   Como: {r['como']}.\n   Estraga: {r['falha']}.")
    print("São marcas inventadas: leve o mecanismo, não a cena, a cor, a letra nem a frase. Se nenhuma serve ao assunto, ignore.")
    return 0


def navegador(pw):
    erros = []
    for opcao in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
        try:
            return pw.chromium.launch(**opcao)
        except Exception as e:  # the default build may be missing where a system browser works
            erros.append(str(e).strip().splitlines()[0][:120])
    sys.exit("nenhum navegador abriu: " + " | ".join(erros))


def ver(a) -> int:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    a.saida.mkdir(parents=True, exist_ok=True)
    achados, feitos = [], []
    with sync_playwright() as pw:
        nav = navegador(pw)
        pg = nav.new_page(viewport={"width": 1920, "height": 1920}, device_scale_factor=a.escala)
        pg.goto(a.arte.resolve().as_uri())
        pg.evaluate("document.fonts.ready.then(() => 0)")
        achados += [f"fonte não abriu: {f}" for f in pg.evaluate("[...document.fonts].filter(f => f.status === 'error').map(f => f.family)")]
        telas = pg.locator(".tela").all()
        if not telas:
            sys.exit("nenhum elemento .tela no arquivo")
        for i, t in enumerate(telas, 1):
            arq = a.saida / (f"{a.nome}.png" if a.nome and len(telas) == 1 else f"{a.nome + '-' if a.nome else ''}{i:02d}.png")
            t.screenshot(path=str(arq), animations="disabled")
            feitos.append(arq)
            achados += [f"tela {i}: {x}" for x in t.evaluate(MEDE)]
        nav.close()
    minis = []
    for f in feitos:
        with Image.open(f) as im:
            minis.append(im.convert("RGB").resize((360, round(im.height * 360 / im.width)), Image.LANCZOS))
    col, alt = min(4, len(minis)), max(m.height for m in minis)
    folha = Image.new("RGB", (col * 376 + 16, -(-len(minis) // col) * (alt + 16) + 16), "#8a8a8a")
    for i, m in enumerate(minis):
        folha.paste(m, (16 + i % col * 376, 16 + i // col * (alt + 16)))
    folha.save(a.arte.parent / "folha.png")
    print("\n".join([*(str(f) for f in feitos), f"{a.arte.parent / 'folha.png'} (tamanho de celular)", *achados]))
    return 1 if any(": ? " not in x for x in achados) else 0  # a habit is a question of taste; only a defect fails


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="faz", required=True)
    n = s.add_parser("nova")
    n.add_argument("pasta", type=Path)
    n.add_argument("--telas", type=int, default=1)
    n.add_argument("--tamanho", default="1080x1350")
    r = s.add_parser("repertorio")
    r.add_argument("para", nargs="?", default="")
    r.add_argument("--gira", type=int, default=None, help="começa em outro ponto da lista; sem ele, cada pasta de trabalho começa num ponto próprio")
    r.add_argument("--saida", type=Path, default=Path("repertorio.png"))
    v = s.add_parser("ver")
    v.add_argument("arte", type=Path)
    v.add_argument("--saida", type=Path, default=Path("entrega"))
    v.add_argument("--nome", default="")
    v.add_argument("--escala", type=float, default=1)
    a = ap.parse_args()
    return {"nova": nova, "repertorio": repertorio, "ver": ver}[a.faz](a)


if __name__ == "__main__":
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8")
    sys.exit(main())
