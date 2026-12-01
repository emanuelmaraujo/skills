"""Render original Sulco vinyl-shop motion from vector artwork.

Requires Python, PyMuPDF, fontTools, and FFmpeg on PATH. No online assets.
"""

import argparse
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
from random import Random
import subprocess
import wave
from array import array
from tempfile import TemporaryDirectory

import pymupdf
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parent
FONTS = Path('C:/Windows/Fonts')
FONT_FILES = {'display': 'impact.ttf', 'text': 'bahnschrift.ttf', 'mono': 'consola.ttf'}
W, H = 540, 960
FPS, FRAMES = 24, 192
INK, PAPER, RED, DUST = '#1d1c1b', '#f4ead6', '#e9422c', '#9c8c72'


@lru_cache
def font(face):
    sfnt = TTFont(FONTS / FONT_FILES[face])
    return sfnt.getGlyphSet(), sfnt.getBestCmap(), sfnt['head'].unitsPerEm


@lru_cache
def outline(face, char):
    glyphs, cmap, units = font(face)
    glyph = glyphs[cmap[ord(char)]]
    pen = SVGPathPen(glyphs)
    glyph.draw(pen)
    return pen.getCommands(), glyph.width / units


def line(copy, x, baseline, size, face='text', color=INK, tracking=0, width=None):
    _, _, units = font(face)
    run = [outline(face, char) for char in copy]
    natural = sum(advance * size + tracking for path, advance in run) - tracking
    squeeze = width / natural if width is not None else 1
    cursor = 0
    paths = []
    for path, advance in run:
        if path:
            paths.append(f'<path transform="translate({cursor:.3f} 0) scale({size / units:.6f} {-size / units:.6f})" d="{path}"/>')
        cursor += advance * size + tracking
    return f'<g fill="{color}" transform="translate({x} {baseline}) scale({squeeze:.5f} 1)">{"".join(paths)}</g>'


def rect(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'


def circle(x, y, r, fill, stroke='none', thickness=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{thickness}"/>'


def strip(art, x, y, angle=0, scale=1):
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({angle:.2f}) scale({scale:.4f})">{art}</g>'


def grit():
    rng = Random(291)
    marks = []
    for _ in range(900):
        x, y = rng.randrange(W), rng.randrange(H)
        marks.append(circle(x, y, rng.choice((.3,.45,.6,.85)), rng.choice((DUST, PAPER, INK))))
    return '<g opacity=".17">'+''.join(marks)+'</g>'


GRAIN = grit()


def wordmark(color):
    return line('SULCO', 42, 132, 34, 'display', color, 1.4)


def rule(x, y, w, color):
    return rect(x,y,w,1,color)


@lru_cache
def grooves():
    rings = []
    for r in range(100, 251, 3):
        ring_color = ('#292827', '#403834', '#211f1f', '#514341')[r % 4]
        rings.append(circle(0,0,r,'none',ring_color,.75 if r % 7 else 1.5))
    return ''.join(rings)


def record(x, y, scale, rotation, muted=False):
    field, mark = ('#292625', '#665951') if muted else (RED, INK)
    label = circle(0,0,89,field)+circle(0,0,76,'none',mark,.8)+circle(0,0,72,'none',mark,.5)
    label += line('SULCO',-37,-22,27,'display',mark,0.4)
    label += rule(-52,-12,104,mark)+rule(-52,15,104,mark)
    label += line('33⅓ RPM',-33,40,13,'mono',mark,1.2)
    label += circle(0,0,5,INK)+circle(0,0,2,PAPER)
    shapes = circle(0,0,254,INK, '#322827', 1)+grooves()+label
    shapes += '<path d="M 0,-254 C 140,-254 253,-151 254,0 C 177,-66 90,-123 21,-153 Z" fill="#d3a99b" opacity=".09"/>'
    return strip(shapes,x,y,rotation,scale)


def sleeve(x,y,rotation):
    art = rect(-138,-138,276,276,RED)+rect(-122,-122,244,244,'none')
    art += '<rect x="-124" y="-124" width="248" height="248" fill="none" stroke="#201916"/>'
    art += circle(0,0,95,'none',INK,1.2)+circle(0,0,75,'none',INK,1)
    art += '<path d="M -112,61 C -21,-25 -31,-111 98,-72 M -78,101 C 13,21 11,-79 111,-38" fill="none" stroke="#251d1b" stroke-width="1.5"/>'
    art += line('SULCO', -92, 22, 74, 'display', INK, 0, 184)
    art += line('SEBO DE VINIL', -51, 75, 13, 'mono', PAPER, 0.5)
    return strip(art,x,y,rotation)


def ease(q):
    q = min(1,max(0,q))
    return q*q*(3-2*q)


def opening(t):
    motion = ease((t-.12)/1.06)
    return (rect(0,0,W,H,PAPER)+wordmark(INK)+line('SEBO DE VINIL',352,131,16,'mono',INK,0.7)
            +rule(41,151,458,INK)+line('VIRE O',40,276,146,'display',INK,0,454)
            +line('DISCO.',40,405,152,'display',RED,0,455)
            +record(207+161*motion,590-28*motion,.72,86+146*t)
            +sleeve(158-48*motion,649,-11+5*motion)
            +line('UM OUTRO SOM PARA A SUA ESTANTE.',42,812,16,'mono',INK,.15))


def closer(t):
    settle = ease((t-1.80)/.74)
    return (rect(0,0,W,H,RED)+wordmark(INK)+line('GARIMPO DE FIM DE SEMANA',42,174,17,'mono',INK,.4)
            +record(190+112*settle,459+15*settle,1.02,265+122*t)
            +rect(30,648,390,112,PAPER)+line('CAVAR.',43,720,83,'display',INK,0,363)
            +line('DISCOS USADOS • SELEÇÃO SULCO',42,807,17,'mono',INK,.3))


def offer(t):
    enter = ease((t-3.76)/.43)
    return (rect(0,0,W,H,INK)+wordmark(PAPER)+line('SEBO DE VINIL',352,131,16,'mono',PAPER,.7)
            +rule(41,151,458,'#7d766b')
            +record(510+140*(1-enter),417,.92,310+29*t,muted=True)
            +line('TRÊS LPs',39,356,135,'display',PAPER,0,454)
            +line('R$ 90',42,535,224,'display',RED,0,452)
            +line('DA SELEÇÃO DE USADOS',43,595,24,'text',PAPER,1.1)
            +rule(42,626,456,'#7d766b')
            +line('SÁB 12/12  •  11H–18H',42,673,33,'text',PAPER,0.35)
            +line('Na loja, enquanto',43,711,24,'text',PAPER,.35)
            +line('durar o estoque.',43,738,24,'text',PAPER,.35)
            +line('GARIMPE NA SULCO',42,804,33,'text',PAPER,1.15)
            +'<path d="M 397 793 H 498 M 479 778 L 498 793 L 479 808" fill="none" stroke="#e9422c" stroke-width="3"/>')


def frame(t):
    stage = opening(t) if t < 1.75 else closer(t) if t < 3.75 else offer(t)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{stage}{GRAIN}</svg>'


def image(svg,png=True):
    with pymupdf.open(stream=svg.encode(),filetype='svg') as document:
        pixmap = document[0].get_pixmap(colorspace=pymupdf.csRGB, alpha=False)
        return pixmap.tobytes('png') if png else pixmap.samples


def track(path):
    rng = Random(409)
    rate = 48000
    accents = (0,.24,.61,1.24,1.75,2.5,3.75,4.1)
    def sound(i):
        clock=i/rate
        level=0.
        for onset in accents:
            t=clock-onset
            if 0<=t<.18:
                level += ((1-t/.18)**4)*(sin(2*pi*(86*t-54*t*t))*.51+rng.uniform(-.21,.21))
        if clock<3.86:
            level+=(rng.uniform(-1,1)*.035)*(1-ease(clock-2.9))
        return round(level*13700)
    samples=array('h',(sound(i) for i in range(rate*FRAMES//FPS)))
    with wave.open(str(path),'wb') as audio:
        audio.setparams((1,2,rate,0,'NONE','not compressed'))
        audio.writeframes(samples.tobytes())


def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--preview',action='store_true')
    options=args.parse_args()
    times = {'abertura':.98,'detalhe':2.68,'oferta':5.7}
    for name,t in times.items():
        (ROOT/f'{name}.png').write_bytes(image(frame(t)))
    (ROOT/'oferta.svg').write_text(frame(times['oferta']),encoding='utf-8')
    if options.preview:
        return
    with TemporaryDirectory() as scratch:
        soundtrack=Path(scratch)/'sulco.wav'
        track(soundtrack)
        command=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
                 '-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-i',str(soundtrack),'-c:v','libx264',
                 '-crf','18','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(ROOT/'sulco.mp4')]
        with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
            for n in range(FRAMES):
                encoder.stdin.write(image(frame(n/FPS),png=False))
            encoder.stdin.close()
            if encoder.wait():
                raise SystemExit('FFmpeg failed')


if __name__=='__main__':
    main()
