"""Check rendered social images against measured critical boxes and forbidden areas."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw


def box(value):
    if (not isinstance(value, list) or len(value) != 4
            or any(type(number) is not int for number in value)
            or value[0] >= value[2] or value[1] >= value[3]):
        raise ValueError(f"invalid box: {value!r}")
    return value


def contains(outer, inner):
    return all(outer[index] <= inner[index] for index in (0, 1)) and all(
        outer[index] >= inner[index] for index in (2, 3)
    )


def intersects(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def audit(manifest, output):
    data = json.loads(manifest.read_text(encoding="utf-8"))
    assets = data["assets"]
    if not assets:
        raise ValueError("manifest has no assets")
    names = set()
    findings = []
    with_output = output is not None
    if with_output:
        output.mkdir(parents=True, exist_ok=True)
    for asset in assets:
        name = asset["file"]
        if Path(name).name != name or name in names:
            raise ValueError(f"invalid or duplicate image file: {name}")
        names.add(name)
        with Image.open(manifest.parent / name) as encoded:
            image = encoded.convert("RGB")
        canvas = [0, 0, *image.size]
        safe = box(asset["safe"])
        if not contains(canvas, safe) or list(image.size) != asset["size"]:
            findings.append(f"{name}: canvas or safe area differs from contract")
        blocked = [box(region) for region in asset.get("blocked", [])]
        marks = ImageDraw.Draw(image)
        marks.rectangle(safe, outline="#66ff91", width=3)
        for region in blocked:
            marks.rectangle(region, outline="#ffd940", width=3)
        for label, bounds in asset["critical"].items():
            bounds = box(bounds)
            if not contains(safe, bounds) or any(intersects(bounds, region) for region in blocked):
                findings.append(f"{name}: {label} intersects unsafe area: {bounds}")
                marks.rectangle(bounds, outline="#ff1744", width=4)
            else:
                marks.rectangle(bounds, outline="#64d9ff", width=3)
        if with_output:
            with (output / (name + ".proof.png")).open("xb") as proof:
                image.save(proof, format="PNG")
    return {"assets_checked": len(names), "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--overlays", type=Path)
    args = parser.parse_args()
    try:
        report = audit(args.manifest, args.overlays)
    except (KeyError, OSError, TypeError, ValueError, Image.DecompressionBombError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return bool(report["findings"])


if __name__ == "__main__":
    raise SystemExit(main())
