"""Check a final script or ad against a literal brand supplied in the brief."""
import argparse
from pathlib import Path
import re
import unicodedata


def check(text, brand):
    def normalize(value):
        return " ".join(unicodedata.normalize("NFC", value).split())

    name = normalize(brand)
    if not name:
        raise ValueError("Informe a marca do briefing.")
    final = normalize(text)
    errors = []
    if not any(re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", final) for n in (name, name.upper())):
        errors.append("Marca ausente ou divergente. Confira a assinatura.")
    if re.search(r"\[\s*(?:marca|brand|logo|nome da marca)\s*\]", final.casefold()):
        errors.append("Placeholder de marca na entrega.")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--brand", required=True)
    args = parser.parse_args()
    try:
        errors = check(args.file.read_text(encoding="utf-8-sig"), args.brand)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    for error in errors:
        print(error)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
