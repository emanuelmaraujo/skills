"""Build the current-library visual study with Pillow and FFmpeg."""
from pathlib import Path
import io
import math
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps

DIR = Path(__file__).resolve().parent
ASSET = DIR.parents[1] / "social-campaign-lab" / "campo-aberto.jpg"
FONTS = Path("C:/Windows/Fonts")
SIZE = (540, 960)
CREAM, INK, LIME, ORANGE = "#f3eed5", "#18201b", "#d7f252", "#ef5e26"
FPS, SECONDS = 24, 8


def text(draw, xy, message, size, fill, condensed=False):
    family = "impact.ttf" if condensed else "bahnschrift.ttf"
    draw.text(xy, message, font=ImageFont.truetype(FONTS / family, size),
              anchor="lt", fill=fill)


def ease(t):
    return 1 - (1 - min(1, max(0, t))) ** 3


def artwork(photo, intro=0, sell=True):
    image = Image.new("RGB", SIZE, CREAM)
    draw = ImageDraw.Draw(image)
    for y in range(10, 940, 27):
        points = [(x, y+9*math.sin(x/78+y/144+intro)+14*math.sin(x/188-y/150))
                  for x in range(0, 550, 6)]
        draw.line(points, fill="#ddd9c1", width=1)
    edge = round(227 + intro*57)
    mask = Image.new("L", SIZE)
    ImageDraw.Draw(mask).polygon([(edge+52,171),(540,123),(540,636),(edge-42,647)], fill=255)
    behind = Image.new("RGB", SIZE, "#043ca6")
    behind.paste(ImageOps.fit(photo, (410,512), centering=(.51,.44)), (146,130))
    image.paste(behind, (0,0), mask)
    draw.polygon([(0,0),(540,0),(540,81),(0,108)], fill=INK)
    draw.polygon([(0,637),(540,613),(540,960),(0,960)], fill=INK)
    draw.polygon([(52,118),(206,110),(206,145),(52,153)], fill=LIME)
    text(draw,(61,120),"CAMPO ABERTO",16,INK)
    text(draw,(54,243),"ROTA",83,INK,True)
    text(draw,(54,331),"LIVRE.",79,INK,True)
    draw.line((63, 459, 142, 440, 128, 471), fill=ORANGE, width=6, joint="curve")
    if sell:
        text(draw,(54,640),"GARRAFA TÉRMICA / 600 mL",19,CREAM)
        text(draw,(54,672),"R$ 89,90",51,LIME,True)
        text(draw,(269,681),"Confira a oferta",21,LIME)
        draw.line((269,710,440,710),fill=LIME,width=2)
        text(draw,(54,743),"Até 15/12/2026, enquanto durar o estoque.",17,CREAM)
    else:
        text(draw,(54,671),"GARRAFA TÉRMICA / 600 mL",22,CREAM)
    return image


def frame(photo, close, index):
    t = index/FPS
    if t < 1.25:
        return artwork(photo, 1-ease(t/.67), sell=False)
    if t < 3.5:
        progress = ease((t-1.25)/.4)
        image = artwork(photo,sell=False)
        edge = 540-round(progress*540)
        image.paste(close.crop((edge,0,540,960)), (edge,0))
        if progress > .96:
            draw = ImageDraw.Draw(image)
            draw.polygon([(0,649),(540,616),(540,960),(0,960)],fill=INK)
            text(draw,(54,674),"TAMPA DE ROSCA",44,CREAM,True)
            text(draw,(55,738),"PRETA",22,LIME)
        return image
    image = artwork(photo)
    edge = round((1-ease((t-3.5)/.47))*540)
    if edge:
        ImageDraw.Draw(image).polygon([(edge,0),(0,0),(0,960),(max(0,edge-80),960)], fill=ORANGE)
    return image


def main():
    with Image.open(ASSET) as source:
        photo = source.convert("RGB")
    close = ImageOps.fit(photo.crop((239,76,913,640)), SIZE, centering=(.50,.35))
    artwork(photo).save(DIR / "story.png")
    tone = "0.20*sin(2*PI*104*t)*between(t\\,0.00\\,0.11)+0.16*sin(2*PI*176*t)*between(t\\,1.25\\,1.37)+0.20*sin(2*PI*91*t)*between(t\\,3.50\\,3.63)"
    args = ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS),
            "-vcodec", "png", "-i", "-", "-f", "lavfi", "-i",
            f"aevalsrc={tone}:s=24000:d={SECONDS}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-movflags", "+faststart", str(DIR / "story.mp4")]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for index in range(FPS*SECONDS):
            with io.BytesIO() as buffer:
                frame(photo, close, index).save(buffer,format="PNG",compress_level=1)
                encoder.stdin.write(buffer.getvalue())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg could not render the Story")


if __name__ == "__main__":
    main()
