"""Create the still and clip for condition B from the frozen photograph."""
from array import array
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path
import argparse
import random
import subprocess
import tempfile
import wave

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PHOTO = HERE.parent.parent / "social-campaign-lab" / "campo-aberto.jpg"
W, H, FPS, LENGTH = 540, 960, 24, 8
NAVY, WHITE, ORANGE, SKY = "#061236", "#fff4e6", "#ff954c", "#aacdff"
FONTS = Path("C:/Windows/Fonts")
with Image.open(PHOTO) as source:
    ASSET = source.convert("RGB")


@lru_cache
def font(size, face):
    return ImageFont.truetype(str(FONTS / face), size)


def text(layer, x, y, message, size, color=WHITE, face="impact.ttf"):
    ImageDraw.Draw(layer).text((x,y), message, font=font(size,face), fill=color, anchor="lt")


def ease(t):
    return 0.5 - 0.5 * cos(pi * max(0,min(1,t)))


def rim_mask():
    mask = Image.new("L", ASSET.size)
    draw = ImageDraw.Draw(mask)
    # Trace the source photograph's handle, lid and body.
    draw.polygon([(422,252),(425,224),(436,184),(459,153),(489,132),(523,122),
                  (567,118),(606,122),(640,137),(660,157),(678,189),(688,221),
                  (693,254),(694,324),(688,339),(695,364),(704,373),(721,391),
                  (729,413),(724,1176),(719,1200),(699,1216),(667,1224),
                  (452,1226),(422,1222),(399,1215),(385,1200),(379,1175),
                  (378,421),(385,394),(399,372),(415,361),(418,343),
                  (419,331),(418,268)],fill=255)
    draw.polygon([(440,244),(447,217),(458,187),(478,165),(510,151),(542,145),
                  (571,143),(601,146),(629,156),(651,175),(664,198),(672,232),
                  (675,240),(587,233),(526,233),(477,238)],fill=0)
    return mask


MASK = rim_mask()
RNG = random.Random(2607)
DOTS = [(RNG.random(), RNG.random()) for _ in range(44)]
RAMP = Image.new("L",(1,H))
RAMP.putdata([round(224*max(0,min(1,(line-548)/171))) for line in range(H)])
RAMP = RAMP.resize((W,H))


def photo_layers(scale, left, top):
    size = (round(ASSET.width * scale),round(ASSET.height * scale))
    bounds = (round(left),round(top))
    plate = Image.new("RGB",(W,H),NAVY)
    plate.paste(ASSET.resize(size,Image.Resampling.LANCZOS),bounds)
    matte = Image.new("L",(W,H))
    matte.paste(MASK.resize(size,Image.Resampling.LANCZOS),bounds)
    return plate, matte


def darken(plate):
    return Image.composite(Image.new("RGB",(W,H),NAVY),plate,RAMP)


def opening(t):
    z = ease(t / 2.75)
    plate, matte = photo_layers(.59+.11*z,-19-50*z,-5-20*z)
    out = darken(plate)
    draw = ImageDraw.Draw(out)
    # Friction lines echo the knurled cap and converge on the handle.
    travel = round(30*ease(t/.75))
    for j in range(5):
        draw.arc((18+9*j,122+10*j,520-9*j,600-10*j),
                 186+travel+2*j,260+travel,fill=SKY,width=1 if j<4 else 2)
    text(out,54,118,"Campo Aberto",23,WHITE,"bahnschrift.ttf")
    out.paste(plate,mask=matte)
    text(out,54,210,"GIRE.",112)
    text(out,55,638,"E VÁ.",145,ORANGE)
    return out


def detail(t):
    p = ease(t / 1.45)
    plate, _ = photo_layers(1.03-.14*p,-329+70*p,170+17*p)
    out = Image.blend(plate,Image.new("RGB",(W,H),NAVY),.28)
    out = darken(out)
    draw = ImageDraw.Draw(out)
    for index,(r,offset) in enumerate(DOTS):
        angle = 2*pi*(r+.18*t)
        distance = 102+55*offset+38*ease(t/.5)
        x = 276+cos(angle)*distance
        y = 399+sin(angle)*distance*.69
        if (x<180 or x>371) and 200<y<560:
            draw.ellipse((x,y,x+2,y+2),fill=SKY if index%3 else ORANGE)
    text(out,54,130,"Um giro e pronto.",53)
    text(out,56,650,"Tampa de rosca preta",25,WHITE,"bahnschrift.ttf")
    draw.line((57,694,411,694),fill=ORANGE,width=2)
    text(out,56,713,"Garrafa térmica · 600 mL",24,WHITE,"bahnschrift.ttf")
    return out


def offer():
    plate, matte = photo_layers(.51,35,-5)
    out = darken(plate)
    draw = ImageDraw.Draw(out)
    draw.polygon([(0,660),(540,525),(540,960),(0,960)],fill=NAVY)
    for arc in range(5):
        draw.arc((17+arc*13,141+arc*13,540-arc*13,624-arc*13),
                 124,283,fill=SKY,width=1)
    text(out,54,118,"Campo Aberto",21,WHITE,"bahnschrift.ttf")
    out.paste(plate,mask=matte)
    text(out,52,176,"GIRE.",110)
    draw.rectangle((0,646,540,960),fill=NAVY)
    text(out,54,649,"R$ 89,90",68,ORANGE)
    text(out,57,554,"Garrafa térmica · 600 mL",25,WHITE,"bahnschrift.ttf")
    text(out,57,593,"Tampa de rosca preta",22,WHITE,"bahnschrift.ttf")
    text(out,57,722,"Até 15/12/2026,",20,WHITE,"bahnschrift.ttf")
    text(out,57,746,"enquanto durar o estoque.",20,WHITE,"bahnschrift.ttf")
    text(out,57,779,"Confira a oferta",25,ORANGE,"bahnschrift.ttf")
    return out


FINAL = offer()


def iris(under,over,p,center=(270,383)):
    x,y = center
    r = 810*ease(p)
    mask = Image.new("L",(W,H))
    ImageDraw.Draw(mask).ellipse((x-r,y-r,x+r,y+r),fill=255)
    return Image.composite(over,under,mask)


def frame(t):
    if t < 2.25:
        return opening(t)
    if t < 2.65:
        return iris(opening(t),detail(t-2.25),(t-2.25)/.4)
    if t < 4:
        return detail(t-2.25)
    if t < 4.32:
        return iris(detail(t-2.25),FINAL,(t-4)/.32)
    return FINAL


def audio(path):
    samples = array("h")
    hz = 24000
    for index in range(hz*LENGTH):
        t = index/hz
        value = 0.0
        for onset,strength in ((.02,.42),(.65,.17),(2.25,.55),(4,.45)):
            d = t-onset
            if 0 <= d < .55:
                value += strength*exp(-10*d)*(
                    .61*sin(2*pi*(105*d-24*d*d)) + .39*sin(2*pi*(470*d-140*d*d)))
        samples.append(round(24000*value))
    with wave.open(str(path),"wb") as target:
        target.setparams((1,2,hz,0,"NONE","not compressed"))
        target.writeframes(samples.tobytes())


def render_video(ffmpeg):
    with tempfile.TemporaryDirectory(dir=HERE) as scratch:
        wav = Path(scratch)/"cue.wav"
        audio(wav)
        args = [ffmpeg,"-hide_banner","-loglevel","error","-y","-f","rawvideo",
                "-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),
                "-i","pipe:0","-i",str(wav),"-c:v","libx264","-crf","17","-pix_fmt",
                "yuv420p","-c:a","aac","-movflags","+faststart",str(HERE/"motion.mp4")]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as render:
            for number in range(FPS*LENGTH):
                render.stdin.write(frame(number/FPS).tobytes())
            render.stdin.close()
            if render.wait():
                raise RuntimeError("FFmpeg did not complete")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--ffmpeg",default="ffmpeg")
    args = parser.parse_args()
    FINAL.save(HERE/"story.png")
    if args.preview:
        sheet = Image.new("RGB",(810,480))
        for index,time in enumerate((0,3,6)):
            sheet.paste(frame(time).resize((270,480)),(270*index,0))
        sheet.save(HERE/"preview.png")
    else:
        render_video(args.ffmpeg)
