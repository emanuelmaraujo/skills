"""Separate the illustrated headline from this specific generated poster."""
import argparse
from pathlib import Path

from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with Image.open(args.native) as source:
        crop = source.convert("RGB").crop((34, 103, 752, 553))
    layer = Image.new("RGBA", crop.size)
    pixels = []
    for index, (red, green, blue) in enumerate(crop.get_flattened_data()):
        x, y = index % crop.width, index // crop.width
        if y > 392 and x > 440:  # The rim enters the lower-right corner of this crop.
            opacity = 0
        else:
            opacity = min(255, max(0, round((green - red * .47 - 8) * 4.1)))
        pixels.append((255, 229, 186, opacity))
    layer.putdata(pixels)
    layer.save(args.output, optimize=True)


if __name__ == "__main__":
    main()
