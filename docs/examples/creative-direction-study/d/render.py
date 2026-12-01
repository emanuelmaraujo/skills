"""Campo Aberto control: render the original bottle as a silhouette-led route poster."""
import argparse
from pathlib import Path
import math
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PHOTO = HERE.parents[1] / 'social-campaign-lab/campo-aberto.jpg'
SIZE = (540, 960)
FPS = 24
FRAMES = 192
INK, PAPER, GOLD, RED = '#141f43', '#efefdd', '#fbd04a', '#a13118'
WINDOWS = Path('C:/Windows/Fonts')


def font(face, size):
    return ImageFont.truetype(str(WINDOWS / face), size)


SMALL = font('consola.ttf', 18)
LABEL = font('consolab.ttf', 19)
BODY = font('arialbd.ttf', 23)
HEAD = font('impact.ttf', 78)
LARGE = font('impact.ttf', 127)
PRICE = font('impact.ttf', 68)


def extract():
    with Image.open(PHOTO) as original:
        image = ImageOps.exif_transpose(original).convert('RGBA')
    outline = [
        (423,243),(425,224),(437,193),(451,168),(471,148),(496,132),
        (520,123),(550,116),(586,119),(619,129),(647,146),(668,173),
        (684,202),(692,235),(694,272),(694,324),(688,337),(691,352),
        (687,369),(707,386),(721,412),(730,454),(729,651),(725,858),
        (724,1178),(720,1193),(707,1209),(687,1222),(662,1228),
        (618,1236),(474,1232),(432,1225),(403,1213),(384,1199),
        (378,1181),(378,691),(377,469),(380,422),(388,400),(405,378),
        (424,369),(427,356),(423,343),(429,331),(422,311),
    ]
    hole = [
        (439,242),(444,219),(455,195),(474,176),(497,160),(519,149),
        (551,143),(581,145),(609,153),(638,170),(659,191),(671,215),
        (678,239),(632,236),(587,233),(529,233),(489,236),
    ]
    mask = Image.new('L', image.size)
    pen = ImageDraw.Draw(mask)
    for points, color in ((outline, 255), (hole, 0)):
        pen.polygon([(round(x*image.width/1122), round(y*image.height/1402))
                     for x,y in points], fill=color)
    image.putalpha(mask)
    return image.crop(mask.getbbox())


PRODUCT = extract()


def smooth(value):
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def place(image, x, y, height, angle):
    width = round(PRODUCT.width * height / PRODUCT.height)
    part = PRODUCT.resize((width, height), Image.Resampling.LANCZOS)
    part = part.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    image.paste(part, (round(x-part.width/2), round(y-part.height/2)), part)


def brand(draw, color):
    draw.line((55,112,82,112), fill=color, width=3)
    draw.line((55,122,72,122), fill=color, width=3)
    draw.text((91,118), 'CAMPO ABERTO', font=LABEL, fill=color, anchor='lm')


def opening(t):
    image = Image.new('RGB', SIZE, INK)
    draw = ImageDraw.Draw(image)
    progress = smooth((t-.14)/1.35)
    for index in range(8):
        points = [(round(283 + 138*math.sin(step/38+.38) + index*23 + 60*(1-progress)),
                   117 + step*9) for step in range(88)]
        draw.line(points, fill='#727eaa', width=2)
    # Field behind the wordmark, preserving its contrast as the lines travel.
    draw.rectangle((45, 101, 255, 142), fill=INK)
    brand(draw, PAPER)
    draw.text((54 + round(45*(1-progress)), 187), 'VAI DE', font=HEAD, fill=PAPER, anchor='lt')
    draw.text((51 + round(40*(1-progress)), 285), 'RUA.', font=LARGE, fill=GOLD, anchor='lt')
    place(image, 449-67*progress, 594-52*progress, 555+round(48*progress), -29+13*progress)
    draw.line((54,616,107,616), fill=GOLD, width=2)
    draw.text((54,638), 'GARRAFA TÉRMICA', font=LABEL, fill=PAPER, anchor='lt')
    draw.text((54,675), '600 mL', font=LABEL, fill=GOLD, anchor='lt')
    return image


def detail(t):
    image = Image.new('RGB', SIZE, GOLD)
    draw = ImageDraw.Draw(image)
    progress = smooth((t-1.75)/1.30)
    x = round(349-37*progress)
    y = round(537-39*progress)
    for radius in (160, 216, 285):
        draw.arc((x-radius,y-radius,x+radius,y+radius), 126, 341, fill=RED, width=3)
    draw.rectangle((45, 101, 255, 142), fill=GOLD)
    brand(draw, INK)
    draw.text((54,174), 'PEGA.', font=HEAD, fill=INK, anchor='lt')
    draw.text((54,264), 'GIRA.', font=HEAD, fill=INK, anchor='lt')
    place(image, x+53, y+545, 1170, -20+14*progress)
    draw.rectangle((54,683,310,728), fill=INK)
    draw.text((65,706), 'TAMPA DE ROSCA PRETA', font=LABEL, fill=PAPER, anchor='lm')
    return image


def offer(t):
    image = Image.new('RGB', SIZE, PAPER)
    draw = ImageDraw.Draw(image)
    draw.polygon([(348,0),(540,0),(540,960),(274,960)], fill=GOLD)
    for index in range(10):
        draw.line((400+index*16,0,300+index*23,960), fill='#ba8d28')
    brand(draw, INK)
    draw.text((53,176), 'VAI DE RUA.', font=HEAD, fill=INK, anchor='lt')
    draw.text((56,286), 'GARRAFA TÉRMICA', font=LABEL, fill=INK, anchor='lt')
    draw.text((56,321), '600 mL', font=BODY, fill=INK, anchor='lt')
    draw.text((56,369), 'Tampa de rosca preta', font=SMALL, fill=INK, anchor='lt')
    settle = smooth((t-3.40)/.62)
    place(image, 451-38*settle, 507+38*settle, 468, -16+7*settle)
    draw.line((54,519,273,519), fill=RED, width=2)
    draw.text((53,542), 'R$ 89,90', font=PRICE, fill=RED, anchor='lt')
    draw.text((56,648), 'Até 15/12/2026,', font=SMALL, fill=INK, anchor='lt')
    draw.text((56,678), 'enquanto durar', font=SMALL, fill=INK, anchor='lt')
    draw.text((56,704), 'o estoque.', font=SMALL, fill=INK, anchor='lt')
    draw.rectangle((54,741,283,792), fill=INK)
    draw.text((65,766), 'Confira a oferta', font=BODY, fill=PAPER, anchor='lm')
    return image


def wipe(old, new, progress):
    edge = round(SIZE[0]*smooth(progress))
    old.paste(new.crop((0,0,edge,SIZE[1])), (0,0))
    return old


def frame(t):
    if t < 1.71:
        return opening(t)
    if t < 1.89:
        return wipe(opening(1.71), detail(t), (t-1.71)/.18)
    if t < 3.27:
        return detail(t)
    if t < 3.46:
        return wipe(detail(3.27), offer(t), (t-3.27)/.19)
    return offer(t)


def encode(output):
    audio = ('0.14*sin(2*PI*(53*t-4*t*t))*exp(-13*t)'
             '+0.11*sin(2*PI*87*(t-1.71))*exp(-18*abs(t-1.71))'
             '+0.13*sin(2*PI*61*(t-3.27))*exp(-15*abs(t-3.27))')
    command = ['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo',
               '-pix_fmt','rgb24','-s','540x960','-r',str(FPS),'-i','-','-f','lavfi',
               '-i',f'aevalsrc={audio}:s=48000:d={FRAMES/FPS}','-c:v','libx264',
               '-pix_fmt','yuv420p','-crf','18','-preset','fast','-c:a','aac',
               '-b:a','96k','-shortest','-movflags','+faststart',str(output)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for index in range(FRAMES):
            process.stdin.write(frame(index/FPS).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError('FFmpeg could not encode the control study')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    offer(8).save(HERE / 'story.png')
    if args.preview:
        sheet = Image.new('RGB', (540,320))
        for index,t in enumerate((1.60,2.70,7.60)):
            sheet.paste(frame(t).resize((180,320), Image.Resampling.LANCZOS), (180*index,0))
        sheet.save(HERE / 'preview.png')
    else:
        encode(HERE / 'motion.mp4')


if __name__ == '__main__':
    main()
