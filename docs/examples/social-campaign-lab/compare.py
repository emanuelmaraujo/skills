"""Render the same four-slide retail brief through a reviewed upstream snapshot."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import time
from unittest.mock import patch

from PIL import Image, ImageOps

from build import ORANGE, PRICE, SKU, TERMS, retail_stills

REVISION = "00722be062e804f8ff3ea4b031ebf139116b81e4"
PACKAGE = "skills/instagram-carousel-skill"


def deny_external(*args, **kwargs):
    raise RuntimeError("Network and subprocess fallback disabled during review")


def benchmark(repository, asset, work):
    snapshot = work/"upstream"
    for file in ("scripts/render_carousel.py", "fonts/Inter.ttf", "fonts/InstrumentSerif-Regular.ttf"):
        output = snapshot/file
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(subprocess.check_output(
            ["git", "-C", str(repository), "show", f"{REVISION}:{PACKAGE}/{file}"]))
    shutil.copyfile(asset, work/"photo.jpg")
    spec = {
        "theme": {"preset":"editorial", "ratio":"4:5", "name":"Campo Aberto",
                  "headline_font":"sans", "mode":"dark", "accent":ORANGE},
        "slides": [
            {"type":"cover", "title":"Leve o dia com você.", "kicker":SKU,
             "image":"photo.jpg", "alt":"Garrafa laranja contra fundo azul."},
            {"type":"text", "title":"Da mochila à mesa.", "body":SKU + ". Na cor laranja.",
             "alt":"A garrafa térmica laranja tem 600 mL."},
            {"type":"photo", "image":"photo.jpg", "text":"Feche com um giro. Tampa de rosca preta.",
             "focus_y":0.06, "alt":"Garrafa com tampa de rosca preta."},
            {"type":"text", "title":PRICE,
             "body":SKU + ". " + TERMS + " Confira a oferta.",
             "alt":"Garrafa térmica 600 mL por R$ 89,90 até 15/12/2026, enquanto durar o estoque."},
        ],
    }
    (work/"brief-baseline.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    module_spec = importlib.util.spec_from_file_location("reviewed_renderer", snapshot/"scripts/render_carousel.py")
    module = importlib.util.module_from_spec(module_spec)
    with patch("urllib.request.urlretrieve", deny_external), patch("subprocess.run", deny_external):
        module_spec.loader.exec_module(module)
        started = time.perf_counter()
        report = module.render(spec, str(work), str(work/"baseline"))
        baseline_time = time.perf_counter()-started
    with Image.open(work/"photo.jpg") as image:
        photo = ImageOps.exif_transpose(image).convert("RGB")
    quartz = snapshot/"fonts"
    fonts = {"sans": str(quartz/"Inter.ttf"), "bold": str(quartz/"Inter.ttf"),
             "serif": str(quartz/"InstrumentSerif-Regular.ttf")}
    built = work/"candidate"
    built.mkdir(exist_ok=True)
    started = time.perf_counter()
    for index, (_, art) in enumerate(retail_stills(photo, fonts)):
        if index == 4:
            break
        # The baseline emits JPEG with these settings.
        art.image.save(built/f"slide-{index+1:02d}.jpg", "JPEG", quality=92,
                       optimize=True, progressive=False, subsampling=0)
    candidate_time = time.perf_counter()-started
    results = {"upstream_commit":REVISION, "baseline_seconds":round(baseline_time, 3),
               "candidate_seconds":round(candidate_time, 3),
               "baseline_warnings":report["warnings"], "slides":report["slides"]}
    (work/"metrics.json").write_text(json.dumps(results, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviewed_clone", type=Path)
    parser.add_argument("image", type=Path)
    parser.add_argument("scratch", type=Path)
    args = parser.parse_args()
    args.scratch.mkdir(parents=True, exist_ok=False)
    benchmark(args.reviewed_clone, args.image, args.scratch.resolve())


if __name__ == "__main__":
    main()
