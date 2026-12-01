"""Campo Aberto: product cutout and graphic motion from the original photo."""
import argparse
from array import array
import io
import math
from pathlib import Path
import random
import subprocess
import tempfile
import wave

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

CREAM = "#f6eddc"
COBALT = "#19288c"
DEEP = "#121b56"
FIRE = "#f96226"
FONT_DIR = Path("C:/Windows/Fonts")
SIZE = (540, 960)
FPS = 24
FRAMES = 192


def ease(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)


def cutout(path):
    original = Image.open(path).convert("RGB")
    if original.size != (1122, 1402):
        raise ValueError("The hand-drawn isolation mask matches the frozen 1122 × 1402 photograph.")
    hood = [(378,1175),(379,435),(384,408),(396,389),(417,377),(430,366),(426,344),
            (419,333),(418,286),(422,261),(423,245),(424,210),(433,181),(452,151),
            (481,133),(513,121),(546,116),(580,119),(617,130),(645,149),(668,179),
            (682,210),(691,250),(695,263),(695,323),(691,336),(681,343),(692,364),
            (701,379),(716,393),(726,415),(731,448),(727,1168),(722,1199),(710,1214),
            (693,1224),(657,1234),(609,1238),(504,1237),(453,1230),(418,1223),
            (393,1212),(381,1194)]
    hole = [(444,240),(445,218),(451,197),(465,175),(484,160),(511,149),(540,146),
            (573,147),(600,153),(626,166),(645,185),(660,209),(669,240)]
    mask = Image.new("L", original.size)
    draw = ImageDraw.Draw(mask)
    draw.polygon(hood, fill=255)
    draw.polygon(hole, fill=0)
    original.putalpha(mask.filter(ImageFilter.MinFilter(3)))
    return original.crop((377, 115, 733, 1240))


def typography(canvas, point, text, face, size, color):
    font = ImageFont.truetype(str(FONT_DIR/face), size)
    ImageDraw.Draw(canvas).text(point, text, font=font, fill=color, anchor="lt")


def paste_bottle(canvas, product, middle, height, rotation):
    scaled = ImageOps.contain(product, (height, height))
    scaled = scaled.rotate(rotation, Image.Resampling.BICUBIC, expand=True)
    x = round(middle[0]-scaled.width/2)
    y = round(middle[1]-scaled.height/2)
    canvas.paste(scaled, (x,y), scaled)


def ticks(draw, center, radius, phase, color):
    cx, cy = center
    for i in range(34):
        angle = -2.9 + i*.091 + phase
        short = radius - (15 if i % 5 == 0 else 7)
        draw.line((cx+short*math.cos(angle),cy+short*math.sin(angle),
                   cx+radius*math.cos(angle),cy+radius*math.sin(angle)), fill=color,
                  width=2 if i % 5 == 0 else 1)


def opening(product, t):
    canvas = Image.new("RGB", SIZE, CREAM)
    draw = ImageDraw.Draw(canvas)
    spin = ease((t-.44)/.72)
    draw.ellipse((110,202,611,703), outline="#c0ad94", width=1)
    ticks(draw,(363,452),235,spin*.58,COBALT)
    typography(canvas,(55,119),"CAMPO ABERTO","bahnschrift.ttf",20,COBALT)
    typography(canvas,(51,244),"VIRA","impact.ttf",154,COBALT)
    typography(canvas,(53,406),"O DIA.","impact.ttf",148,COBALT)
    position = (412 - 11*spin, 490-29*spin)
    paste_bottle(canvas,product,position,536,-14+19*spin)
    draw.line((55,737,462,737), fill=COBALT,width=2)
    typography(canvas,(55,756),"GARRAFA TÉRMICA / 600 mL","bahnschrift.ttf",19,COBALT)
    return canvas


def detail(product, t):
    canvas = Image.new("RGB", SIZE, DEEP)
    draw = ImageDraw.Draw(canvas)
    act = ease((t-1.75)/.48)
    ticks(draw,(344,379),234,-.54*act,FIRE)
    typography(canvas,(55,120),"CAMPO ABERTO","bahnschrift.ttf",20,CREAM)
    paste_bottle(canvas,product,(345,788),1060,8-12*act)
    typography(canvas,(54,544),"UM","impact.ttf",118,CREAM)
    typography(canvas,(53,669),"GIRO.","impact.ttf",115,CREAM)
    typography(canvas,(56,792),"TAMPA DE ROSCA PRETA","bahnschrift.ttf",17,CREAM)
    return canvas


def offer(product, t=8):
    canvas = Image.new("RGB", SIZE, COBALT)
    draw = ImageDraw.Draw(canvas)
    settle = ease((t-3.65)/.55)
    draw.polygon([(399,0),(540,0),(540,960),(236,960)], fill=DEEP)
    ticks(draw,(438,448),203,.12,FIRE)
    paste_bottle(canvas,product,(405+40*(1-settle),503),497,12)
    typography(canvas,(55,122),"CAMPO ABERTO","bahnschrift.ttf",20,CREAM)
    typography(canvas,(53,217),"VIRA O DIA.","impact.ttf",75,CREAM)
    typography(canvas,(56,314),"GARRAFA TÉRMICA","bahnschrift.ttf",22,CREAM)
    typography(canvas,(56,344),"600 mL  /  LARANJA","bahnschrift.ttf",19,CREAM)
    typography(canvas,(51,429),"R$ 89,90","impact.ttf",69,"#ff9b68")
    typography(canvas,(56,530),"Até 15/12/2026","bahnschrift.ttf",23,CREAM)
    typography(canvas,(56,568),"Enquanto durar o estoque.","bahnschrift.ttf",19,CREAM)
    draw.line((56,710,244,710), fill=FIRE, width=3)
    typography(canvas,(55,728),"Confira a oferta","bahnschrift.ttf",25,CREAM)
    return canvas


def frame(product, t):
    if t < 1.625:
        return opening(product, t)
    if t < 3.625:
        return detail(product, t)
    return offer(product, t)


def sound(path):
    rate = 48000
    noise = random.Random(301)
    samples = array("h")
    accents = [(0,117,.12),(0.53,184,.28),(1.625,149,.21),(2.32,266,.08),(3.625,98,.65)]
    for n in range(rate * FRAMES//FPS):
        t = n/rate
        value = 0
        for onset,pitch,duration in accents:
            phase=t-onset
            if 0 <= phase < duration:
                envelope=(1-phase/duration)**3
                tone=math.sin(2*math.pi*(pitch*phase-25*phase*phase))
                value+=envelope*(.64*tone+.26*noise.uniform(-1,1))
        samples.append(round(value*12000))
    with wave.open(str(path),"wb") as track:
        track.setparams((1,2,rate,0,"NONE","not compressed"))
        track.writeframes(samples.tobytes())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--ffmpeg")
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    product=cutout(args.photo)
    offer(product).save(args.output/"story.png")
    if not args.ffmpeg:
        return
    with tempfile.TemporaryDirectory() as tmp:
        audio=Path(tmp)/"cue.wav"
        sound(audio)
        cmd=[args.ffmpeg,"-hide_banner","-loglevel","error","-y","-f","image2pipe","-framerate",
             str(FPS),"-vcodec","png","-i","-","-i",str(audio),"-c:v","libx264","-crf","18",
             "-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(args.output/"story.mp4")]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
            for index in range(FRAMES):
                with io.BytesIO() as data:
                    frame(product,index/FPS).save(data,format="PNG",compress_level=1)
                    encoder.stdin.write(data.getvalue())
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("FFmpeg failed")


if __name__=="__main__":
    main()
