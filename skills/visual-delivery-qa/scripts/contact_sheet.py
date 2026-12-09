"""Inspect PNG/JPEG/WebP exports in the order supplied and make a labeled sheet."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


def create_sheet(files, output):
    tile_width, columns = 380, min(4, len(files))  # 360 px of artwork: the width a phone shows
    ratios = []
    for file in files:
        with Image.open(file) as source:
            size = ImageOps.exif_transpose(source).size
            ratios.append(size[1] / size[0])
    tile_height = round(min(max(ratios), 2.2) * 360) + 38
    rows = (len(files) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * tile_width, rows * tile_height), "#eeeeea")
    draw = ImageDraw.Draw(sheet)
    for index, file in enumerate(files):
        with Image.open(file) as source:
            oriented = ImageOps.exif_transpose(source)
            preview = oriented.convert("RGBA")
            preview.thumbnail((tile_width - 20, tile_height - 38))
            x = index % columns * tile_width + (tile_width - preview.width) // 2
            y = index // columns * tile_height
            sheet.paste(preview, (x, y + 8), preview)
            draw.text((index % columns * tile_width + 10, y + tile_height - 25),
                      f"{index + 1:02d} {file.stem[:22]} {oriented.width}x{oriented.height}",
                      fill="#242424")
    with output.open("xb") as destination:
        sheet.save(destination, format="PNG")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("inputs", type=Path, nargs="+")
    options = parser.parse_args()
    try:
        create_sheet(options.inputs, options.output)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
