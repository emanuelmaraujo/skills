"""Reproduce the original social campaign proofs with Pillow and optional FFmpeg."""
import argparse
import io
import json
import math
from pathlib import Path
import subprocess
import tempfile
import wave
from array import array

from PIL import Image, ImageDraw, ImageFont, ImageOps

FONTS = Path("C:/Windows/Fonts")
PRICE = "R$ 89,90"
TERMS = "Até 15/12/2026 · enquanto durar o estoque."
SKU = "Garrafa térmica · 600 mL"
BLUE, INK, WHITE, ORANGE = "#192cb9", "#1e1a19", "#fff6e8", "#ff9758"
FPS = 24
SHOT_FRAMES = 72


class Art:
    def __init__(self, size, background, fonts, vertical=False):
        self.image = Image.new("RGB", size, background)
        self.draw = ImageDraw.Draw(self.image)
        self.fonts = fonts
        self.size = size
        self.safe = [54, 112, 464, 810] if vertical else [48, 46, size[0]-48, size[1]-47]
        self.critical = {}
        self.blocked = []

    def text(self, label, copy, x, y, size, color, face="sans", spacing=4):
        font = ImageFont.truetype(self.fonts[face], size)
        bounds = self.draw.multiline_textbbox((x, y), copy, font=font, spacing=spacing, anchor="la")
        self.draw.multiline_text((x, y), copy, font=font, fill=color, spacing=spacing, anchor="la")
        self.critical[label] = list(bounds)

    def photo(self, source, region, centering=(.5, .53)):
        left, top, right, bottom = region
        self.image.paste(ImageOps.fit(source, (right-left, bottom-top), centering=centering), (left, top))

    def save(self, folder, name, manifest):
        filename = name + ".png"
        self.image.save(folder / filename)
        manifest.append({"file": filename, "size": self.size, "safe": self.safe,
                         "critical": self.critical, "blocked": self.blocked})


def retail_stills(photo, fonts):
    for index in range(4):
        paper = [BLUE, WHITE, ORANGE, BLUE][index]
        art = Art((1080, 1350), paper, fonts)
        d = art.draw
        label = f"CAMPO ABERTO   /   {index+1:02d}"
        if index == 0:
            art.photo(photo, (178, 272, 902, 1180))
            for column in (102, 972):
                d.line((column, 394, column, 1062), fill=ORANGE, width=4)
            d.rectangle((0, 0, 1080, 272), fill=BLUE)
            art.text("marca", label, 65, 46, 27, WHITE, "bold")
            art.text("abertura", "Leve o dia com você.", 62, 112, 91, WHITE, "bold")
            d.rectangle((0, 1180, 1080, 1350), fill=BLUE)
            art.text("produto", SKU, 65, 1196, 38, WHITE, "bold")
            art.text("indicação", "Deslize para ver os detalhes", 66, 1250, 26, WHITE)
        elif index == 1:
            art.photo(photo, (495, 238, 1080, 1090), (.48,.60))
            art.text("marca", label, 65, 54, 27, INK, "bold")
            art.text("contexto", "Da mochila\nà mesa.", 65, 285, 79, INK, "bold", 0)
            art.text("produto", "Garrafa térmica\n600 mL", 68, 570, 43, INK)
            art.text("cor", "Na cor laranja.", 68, 741, 29, INK)
            d.line((66, 1140, 1080, 1140), fill=BLUE, width=9)
            art.text("ação", "Veja a tampa no próximo slide.", 66, 1200, 31, INK)
        elif index == 2:
            art.photo(photo, (0, 240, 1080, 895), (.50,.06))
            art.text("marca", label, 65, 54, 27, INK, "bold")
            art.text("evidência", "Feche com um giro.", 64, 104, 77, INK, "bold")
            art.text("detalhe", "Tampa de rosca preta.", 66, 965, 53, INK, "bold")
            art.text("corpo", "A mesma garrafa, vista de perto.", 68, 1065, 35, INK)
            d.line((0, 1140, 1014, 1140), fill=BLUE, width=9)
            art.text("sequência", "Oferta na próxima tela.", 68, 1201, 31, INK)
        else:
            d.rectangle((0, 0, 1080, 1350), fill=BLUE)
            art.photo(photo, (615, 275, 1080, 1050))
            art.text("marca", label, 65, 54, 27, WHITE, "bold")
            art.text("produto", "Garrafa térmica\n600 mL", 65, 270, 63, WHITE, "bold")
            art.text("preço", PRICE, 63, 503, 112, ORANGE, "bold")
            art.text("condição", "Até 15/12/2026, enquanto\ndurar o estoque.", 67, 673, 37, WHITE)
            art.text("ação", "Confira a oferta", 66, 1055, 48, WHITE, "bold")
        yield f"carrossel-{index+1:02d}", art

    feed = Art((1080, 1080), BLUE, fonts)
    feed.photo(photo, (446, 0, 1080, 1080), (.52,.51))
    feed.text("marca", "CAMPO ABERTO", 57, 52, 27, WHITE, "bold")
    feed.text("produto", "Garrafa\ntérmica\n600 mL", 57, 258, 86, WHITE, "bold", 0)
    feed.text("preço", PRICE, 57, 686, 64, ORANGE, "bold")
    feed.text("condição", "Até 15/12/2026, enquanto\ndurar o estoque.", 59, 783, 27, WHITE)
    feed.text("ação", "Confira a oferta", 59, 951, 28, WHITE, "bold")
    yield "feed", feed

    ad = Art((1080, 1080), ORANGE, fonts)
    ad.photo(photo, (0, 163, 547, 1080))
    ad.text("marca", "CAMPO ABERTO", 59, 49, 34, INK, "bold")
    ad.text("produto", "600 mL\npara levar.", 581, 235, 77, INK, "bold")
    ad.text("preço", PRICE, 581, 559, 74, INK, "bold")
    ad.text("condição", "Até 15/12/2026, enquanto\ndurar o estoque.", 586, 685, 28, INK)
    ad.text("ação", "Confira a oferta", 583, 944, 35, INK, "bold")
    yield "anuncio", ad


def story(photo, fonts, scene, progress=1, reel=False):
    palette = (BLUE, WHITE, BLUE)
    art = Art((540, 960), palette[scene], fonts, vertical=True)
    d = art.draw
    if scene == 0:
        art.photo(photo, (107, 280, 433, 687))
        d.rectangle((0, 686, 540, 960), fill=BLUE)
        art.text("marca", "CAMPO ABERTO", 58, 119, 19, WHITE, "bold")
        art.text("gancho", "Leve o dia\ncom você.", 56, 158 + round(20*(1-progress)), 51, WHITE, "bold", 1)
        art.text("produto", SKU, 58, 702, 23, WHITE, "bold")
    elif scene == 1:
        art.photo(photo, (0, 228, 540, 610), (.5,.06))
        art.text("marca", "CAMPO ABERTO", 58, 119, 19, INK, "bold")
        art.text("prova", "Tampa de rosca", 57, 159 + round(20*(1-progress)), 44, INK, "bold")
        if reel:
            art.text("detalhe", "Feche com um giro.", 58, 623, 33, INK, "bold")
        else:
            art.text("interação editorial", "Para onde ela vai com você?", 58, 623, 26, INK, "bold")
            art.blocked.append([60, 675, 455, 785])
    else:
        d.rectangle((0, 504, 540, 960), fill=ORANGE)
        art.text("marca", "CAMPO ABERTO", 58, 119, 19, WHITE, "bold")
        art.text("produto", "Garrafa térmica\n600 mL", 56, 181, 49, WHITE, "bold")
        art.text("preço", PRICE, 56, 343 + round(20*(1-progress)), 88, WHITE, "bold")
        art.text("condição", "Até 15/12/2026, enquanto\ndurar o estoque.", 57, 543, 31, INK)
        art.text("ação", "Confira a oferta", 56, 705, 37, INK, "bold")
    return art


def segment_stills(fonts):
    # Each art direction has its own grid, graphic subject and typography.
    restaurant = Art((1080, 1080), "#f9dbc1", fonts)
    d = restaurant.draw
    d.ellipse((605, 247, 1030, 675), fill="#b12126")
    d.ellipse((647, 294, 986, 631), outline="#f9dbc1", width=4)
    for offset in range(6):
        d.arc((680+10*offset, 310+15*offset, 979-6*offset, 562+12*offset), 18, 242,
              fill="#fbbd59", width=8)
    restaurant.text("marca","MESA DE DOMINGO",62,55,28,"#731917","bold")
    restaurant.text("título","Nhoque\nde domingo",59,249,103,"#731917","serif",0)
    restaurant.text("oferta","Menu de 13/12 · R$ 48",63,760,53,"#731917","bold")
    restaurant.text("condição","Consumo no salão · das 12h às 15h",65,866,33,"#731917")
    yield "restaurante", restaurant

    tech = Art((1080,1080),"#111723",fonts)
    d = tech.draw
    d.line([(74,854),(304,788),(480,823),(706,665),(993,604)],fill="#b4f464",width=9)
    d.line((75,901,1003,901),fill="#91a2c0",width=2)
    for x,y in [(74,854),(304,788),(480,823),(706,665),(993,604)]:
        d.ellipse((x-11,y-11,x+11,y+11),fill="#b4f464")
    tech.text("marca","OFICINA DE DADOS",74,64,27,"#b4f464","bold")
    tech.text("título","O cache está\najudando?",72,208,108,"#f7f6ee","bold",0)
    tech.text("prova","Compare os tempos antes e depois.",75,514,42,"#f7f6ee")
    tech.text("legenda","Traçado ilustrativo · sem dados medidos",75,945,29,"#f7f6ee")
    yield "tecnologia", tech
    for index, (title, detail, bg, fg, accent) in enumerate([
        ("O cache está\najudando?", "Um teste em três passos.", "#111723", "#f7f6ee", "#b4f464"),
        ("Mude uma\nvariável.", "Mantenha a mesma rota, carga e máquina.", "#f7f6ee", "#111723", "#406729"),
        ("Compare a\nmesma métrica.", "Registre a mediana antes e depois.", "#b4f464", "#111723", "#24330f"),
    ], start=1):
        card = Art((1080,1350),bg,fonts)
        card.text("marca",f"OFICINA DE DADOS / {index:02d}",65,63,32,accent,"bold")
        card.text("título",title,63,231,120 if index == 3 else 132,fg,"bold",2)
        card.text("detalhe",detail,68,924,45,fg)
        card.text("continuidade","TESTE DE CACHE",69,1210,30,fg,"bold")
        if index == 1:
            card.draw.line([(66,795),(329,690),(448,747),(790,590),(1080,557)],fill=accent,width=12)
        elif index == 2:
            card.draw.line([(0,557),(295,585),(495,689),(1080,660)],fill=accent,width=12)
            for x,y in [(295,585),(495,689)]:
                card.draw.ellipse((x-22,y-22,x+22,y+22),fill=accent)
        else:
            card.draw.line([(0,660),(360,730),(641,704),(1000,626)],fill=accent,width=12)
            card.draw.rectangle((738,761,1013,791),fill=accent)
        yield f"tech-carrossel-{index:02d}", card

    aesthetic = Art((1080,1080),"#f4ede7",fonts)
    d = aesthetic.draw
    d.ellipse((574,152,969,879),fill="#d4a298")
    d.arc((631,212,926,811),0,350,fill="#734451",width=4)
    d.arc((675,285,871,737),26,337,fill="#734451",width=3)
    aesthetic.text("marca","ESTÚDIO ÍRIS",65,65,28,"#573344","bold")
    aesthetic.text("título","Pausa\npara a pele",61,306,101,"#573344","serif",-1)
    aesthetic.text("detalhe","Sessões de cuidado facial.",65,715,35,"#573344")
    aesthetic.text("cta","Consulte horários",65,944,33,"#573344","bold")
    yield "estetica", aesthetic

    services = Art((1080,1080),"#fadb59",fonts)
    d = services.draw
    d.line((800,394,663,719,970,719,800,394),fill="#3b3324",width=13,joint="curve")
    for x,y in [(800,394),(663,719),(970,719)]:
        d.ellipse((x-20,y-20,x+20,y+20),fill="#3b3324")
    services.text("marca","OFICINA DO BAIRRO",60,57,29,"#292217","bold")
    services.text("título","Freio firme.\nPedal leve.",59,220,112,"#292217","bold")
    services.text("serviço","Revisão de bicicletas\ncom hora marcada.",64,650,45,"#292217")
    services.text("cta","Reserve sua revisão",65,939,42,"#292217","bold")
    yield "servicos", services

    institution = Art((1080,1080),"#e8ede0",fonts)
    d = institution.draw
    for x,y,color in [(818,226,"#a4bb90"),(883,426,"#688166"),(734,601,"#cad3a6")]:
        d.ellipse((x-134,y-134,x+134,y+134),fill=color)
    institution.text("marca","CASA COMUM",62,62,28,"#263d31","bold")
    institution.text("título","Livros em\ncirculação.",61,240,107,"#263d31","serif")
    institution.text("evento","Troca de livros no bairro.",63,566,46,"#263d31")
    institution.text("serviço","12/12/2026 · das 10h às 13h\nCentro comunitário",65,759,35,"#263d31")
    institution.text("condição","Entrada gratuita",65,958,30,"#263d31","bold")
    yield "institucional", institution


def soundtrack(path, seconds):
    rate = 48000
    samples = array("h")
    for index in range(rate * seconds):
        time = index / rate
        phase = time % .75
        envelope = (1 - phase / .16) ** 2 if phase < .16 else 0
        pitch = (220, 277, 330, 415)[int(time / .75) % 4]
        samples.append(round(8000 * envelope * math.sin(2 * math.pi * pitch * time)))
    with wave.open(str(path), "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        audio.writeframes(samples.tobytes())


def video(ffmpeg, output, photo, fonts, scenes, is_reel):
    with tempfile.TemporaryDirectory() as scratch:
        cue = Path(scratch)/"cue.wav"
        soundtrack(cue, len(scenes) * SHOT_FRAMES // FPS)
        args = [ffmpeg, "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS),
                "-vcodec", "png", "-i", "-", "-i", str(cue), "-c:v", "libx264", "-crf", "19",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                str(output)]
        with subprocess.Popen(args, stdin=subprocess.PIPE) as process:
            for scene in scenes:
                for moment in range(SHOT_FRAMES):
                    progress = 1 - (1-min(1, moment/12)) ** 3
                    art = story(photo, fonts, scene, progress, reel=is_reel)
                    with io.BytesIO() as data:
                        art.image.save(data, format="PNG", compress_level=1)
                        process.stdin.write(data.getvalue())
            process.stdin.close()
            if process.wait():
                raise RuntimeError(f"Video rendering failed: {output}")


def captions(folder):
    (folder/"reel.srt").write_text(
        "1\n00:00:00,000 --> 00:00:03,000\nLeve o dia com você. " + SKU +
        "\n\n2\n00:00:03,000 --> 00:00:06,000\nTampa de rosca.\n\n3\n"
        "00:00:06,000 --> 00:00:09,000\n" + PRICE + ". " + TERMS + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ffmpeg")
    parser.add_argument("--sans", default=str(FONTS/"arial.ttf"))
    parser.add_argument("--bold", default=str(FONTS/"arialbd.ttf"))
    parser.add_argument("--serif", default=str(FONTS/"georgia.ttf"))
    args = parser.parse_args()
    fonts = {key: getattr(args, key) for key in ("sans","bold","serif")}
    args.output.mkdir(parents=True, exist_ok=True)
    with Image.open(args.photo) as image:
        photo = ImageOps.exif_transpose(image).convert("RGB")
    manifest = []
    for name, art in [*retail_stills(photo, fonts), *segment_stills(fonts)]:
        art.save(args.output, name, manifest)
    for index in range(3):
        art = story(photo, fonts, index)
        art.save(args.output, f"story-{index+1:02d}", manifest)
    # The central square is checked separately as a proxy for an unknown profile crop.
    cover = Art((540,960), BLUE, fonts, vertical=True)
    cover.photo(photo, (229, 219, 540, 733))
    cover.text("capa", "Leve o\ndia com\nvocê.", 56, 285, 46, WHITE, "bold", 0)
    cover.save(args.output, "reel-capa", manifest)
    (args.output/"preflight.json").write_text(
        json.dumps({"assets": manifest}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.ffmpeg:
        video(args.ffmpeg, args.output/"reel.mp4", photo, fonts, (0,1,2), True)
        video(args.ffmpeg, args.output/"story-animado.mp4", photo, fonts, (0,2), False)
        captions(args.output)


if __name__ == "__main__":
    main()
