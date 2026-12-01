"""Build two original fictional briefs with Pillow. Optionally render local MP4s."""
import argparse
import io
import math
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ORLA = ("#ede4d5", "#10353e", "#a9381e")
VIVA = ("#171729", "#fef6e8", "#d9f86d")
FORMATS = {
    "education-1": ("720x900", "Aprenda em casa", "Seu café\namargou?", "Ajuste uma variável por vez.", None, "01 / 03", "orla"),
    "education-2": ("720x900", "Moagem", "Comece mais\ngrosso.", "Mantenha a receita. Mude só a moagem e prove o resultado.", None, "02 / 03", "orla"),
    "education-3": ("720x900", "Tempo de preparo", "Repita o\nque deu certo.", "Anote moagem, quantidade de água e tempo.", None, "03 / 03", "orla"),
    "sale-1": ("720x900", "Torra clara", "Café de\ninverno", "Lote Horizonte · 250 g", None, "01 / 02", "orla"),
    "sale-2": ("720x900", "Lote Horizonte · 250 g", "Para o\nseu filtro", "Válido até 15/12/2026", "R$ 39,90", "Ver o lote", "orla"),
    "institutional-feed": ("840x840", "Estúdio Viva", "O palco é\nde todos.", "Encontros de dança para diferentes níveis de experiência.", None, "Conheça o estúdio", "viva"),
    "offer-story": ("540x960", "Lote Horizonte · 250 g", "Café de\ninverno", "Válido até 15/12/2026", "R$ 39,90", "Ver o lote", "orla"),
    "ad": ("900x600", "Estúdio Viva", "Dança aos\nsábados", "Aula experimental · mediante inscrição", None, "Escolha seu horário", "viva"),
    "flyer": ("700x990", "Estúdio Viva", "Corpo em\nmovimento", "Mostra de dança · 12/12/2026\n14h · Sala Principal", None, "Entrada gratuita", "viva"),
    "banner": ("1000x430", "Lote Horizonte · 250 g", "Café de inverno", "Válido até 15/12/2026", "R$ 39,90", "Ver o lote", "orla"),
    "infographic": ("720x900", "Receita Orla", "Uma dose\npara testar", "20 g de café × 15 = 300 g de água. Exemplo de receita.", None, "Proporção 1:15", "orla"),
}


def wrap(draw, message, font, width):
    lines = []
    for paragraph in message.splitlines():
        line = ""
        for word in paragraph.split():
            candidate = f"{line} {word}".strip()
            if line and draw.textlength(candidate, font=font) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    return "\n".join(lines)


def compose(spec, serif, sans, photo, progress=1):
    size, kicker, title, copy, price, action, identity = spec
    width, height = map(int, size.split("x"))
    background, ink, accent = ORLA if identity == "orla" else VIVA
    canvas = Image.new("RGB", (width, height), background)
    draw = ImageDraw.Draw(canvas)
    margin = round(width * .078)
    wide = width > height
    featured = photo is not None and identity == "orla" and (price or kicker == "Torra clara")
    image_left = round(width * .57) if wide else round(width * .49)
    image_top = margin if wide else round(height * .41)
    polygon_y = round(height * (.63 + .035 * (1 - progress)))
    if featured:
        image_width = width - image_left - margin
        image_height = height - image_top - (margin if wide else round(height * .20))
        fitted = ImageOps.contain(photo, (image_width, image_height))
        canvas.paste(fitted, (image_left + image_width - fitted.width,
                              image_top + round(height * .025 * (1 - progress))))
    elif identity == "viva":
        x = round(width * (.65 if wide else .63))
        polygon_y += round(height * (.08 if wide else .05))
        for index in range(4):
            offset = index * round(width * .042)
            draw.arc((x - offset, polygon_y - height//6, width - margin - 3*round(width*.042) + offset,
                      polygon_y + height//5), 150, 305, fill=accent, width=max(2, width//170))
    elif kicker == "Receita Orla":
        y = round(height * .64)
        unit = round((width - 2 * margin) / 16)
        draw.ellipse((margin, y, margin + unit - 6, y + unit - 6), fill=accent)
        for index in range(1, 16):
            x = margin + index * unit
            draw.ellipse((x, y, x + unit - 6, y + unit - 6), fill=ink)
    elif not wide:
        x = round(width*.72)
        radius = round(width*.135)
        draw.ellipse((x-radius, polygon_y-radius, x+radius, polygon_y+radius), outline=accent, width=3)
        draw.arc((x-radius*.73, polygon_y-radius*.73, x+radius*.73, polygon_y+radius*.73),
                 160, 46, fill=accent, width=9)
    def place(message, position, font_file, size, max_width, color):
        font = ImageFont.truetype(font_file, size)
        text = wrap(draw, message, font, max_width)
        spacing = round(size*.18)
        box = draw.multiline_textbbox(position, text, font=font, spacing=spacing, anchor="la")
        if box[2] > position[0] + max_width or box[3] > height - 12:
            raise ValueError(f"Text out of bounds: {message}: {box}")
        draw.multiline_text(position, text, font=font, fill=color, spacing=spacing, anchor="la")
        return box[3]
    measure = image_left - margin - 14 if wide and featured else width - 2*margin
    label_y = round(height*(.12 if height/width > 1.5 else .10))
    place(kicker.upper(), (margin, label_y), sans, max(16, width//33), measure, accent)
    title_size = min(round(width*(.115 if not wide else .082)), round(height*.142))
    title_bottom = place(title, (margin, round(height*.19)), serif if identity == "orla" else sans,
                         title_size, measure, ink)
    footer = round(height*(.80 if height/width > 1.5 else .90))
    copy_width = measure if wide else (image_left - margin - 10 if featured else round(width * .56))
    copy_top = round(height*.61) if featured and not wide else title_bottom + round(height*.056)
    copy_bottom = place(copy, (margin, copy_top), sans,
                        max(18, min(width//28, height//18)), copy_width, ink)
    if price:
        price_top = copy_bottom + round(height*.025)
        price_bottom = place(price, (margin, price_top), sans, max(25, min(width//17, height//11)),
                             copy_width, ink)
        if price_bottom >= footer - 5:
            raise ValueError(f"Price collides with CTA: {price}")
    elif copy_bottom >= footer - 5:
        raise ValueError(f"Copy collides with CTA: {copy}")
    place(action, (margin, footer), sans, max(19, width//32), measure, accent)
    return canvas


def animate(ffmpeg, output, specs, serif, sans, photo):
    fps = 24
    scene_length = 72
    with subprocess.Popen(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate",
         str(fps), "-vcodec", "png", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(output)],
        stdin=subprocess.PIPE,
    ) as encoder:
        for spec in specs:
            for index in range(scene_length):
                progress = min(1, index / 16)
                eased = (1 - math.cos(math.pi * progress)) / 2
                frame = compose(spec, serif, sans, photo, eased)
                with io.BytesIO() as buffer:
                    frame.save(buffer, format="PNG", compress_level=1)
                    encoder.stdin.write(buffer.getvalue())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f"Video render failed: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--serif", required=True)
    parser.add_argument("--sans", required=True)
    parser.add_argument("--ffmpeg")
    parser.add_argument("--photo", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    photo = None
    if args.photo:
        with Image.open(args.photo) as source:
            photo = ImageOps.exif_transpose(source).convert("RGB")
    for name, spec in FORMATS.items():
        compose(spec, args.serif, args.sans, photo).save(args.output / f"{name}.png")
    with Image.open(args.output / "flyer.png") as source:
        print_proof = ImageOps.contain(source, (400, 600)).convert("RGBA")
    paper = ImageOps.expand(print_proof, 8, "#fffdf5").rotate(8, expand=True, resample=Image.Resampling.BICUBIC)
    mockup = Image.new("RGB", (920, 740), "#bbb2a4")
    shadow = Image.new("L", mockup.size)
    shadow.paste(paper.getchannel("A"), (246, 86))
    shadow = shadow.filter(ImageFilter.GaussianBlur(21))
    mockup.paste("#685d55", (0, 0, *mockup.size), shadow)
    mockup.paste(paper, (220, 56), paper)
    mockup.save(args.output / "flyer-mockup.png")
    if args.ffmpeg:
        story = FORMATS["offer-story"]
        animate(args.ffmpeg, args.output/"offer-story.mp4", [
            ("540x960", "Torra clara", "Café de\ninverno", "Lote Horizonte · 250 g", None,
             "Orla", "orla"), story], args.serif, args.sans, photo)
        animate(args.ffmpeg, args.output/"promo-viva.mp4", [
            ("540x960", "Estúdio Viva", "Dança aos\nsábados", "Turmas para diferentes níveis.", None,
             "Estúdio Viva", "viva"),
            ("540x960", "Estúdio Viva", "Seu próximo\npasso", "Aula experimental mediante inscrição.", None,
             "Escolha seu horário", "viva")], args.serif, args.sans, photo)


if __name__ == "__main__":
    main()
