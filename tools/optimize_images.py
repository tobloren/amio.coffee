#!/usr/bin/env python3
"""
Verkleinert Fotos in images/ und speichert sie als WebP (images/<name>.webp).
Die Originale bleiben unverändert. Danach verweist man in posts.json / index.html
auf die .webp-Dateien (macht das Skript mit --update-refs automatisch).

Aufruf (im Repo-Hauptordner):
    pip3 install Pillow
    python3 tools/optimize_images.py --update-refs
"""
import argparse
import re
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"

MAX_EDGE = 1600        # längste Kante in Pixel (Blog-Fotos)
MAX_EDGE_PORTRAIT_PROFILE = 900   # Profilbild
QUALITY = 80

# Bleiben unverändert (Open-Graph/Vorschaubild, altes Logo)
SKIP = {"coffeetitelpage.jpg", "amio.coffee_altes logo.jpg"}
EXTS = {".jpg", ".jpeg"}


def convert(src: Path) -> Path:
    dst = src.with_suffix(".webp")
    limit = MAX_EDGE_PORTRAIT_PROFILE if src.name == "tobias.jpg" else MAX_EDGE
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)      # Handy-Drehung übernehmen
        im.thumbnail((limit, limit), Image.LANCZOS)
        im.convert("RGB").save(dst, "WEBP", quality=QUALITY, method=6)
    return dst


def update_refs(converted):
    for f in (ROOT / "posts.json", ROOT / "index.html"):
        text = f.read_text(encoding="utf-8")
        new = text
        for src in converted:
            new = re.sub(r"images/" + re.escape(src.name), "images/" + src.with_suffix(".webp").name, new)
        if new != text:
            f.write_text(new, encoding="utf-8")
            print(f"Verweise aktualisiert: {f.name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update-refs", action="store_true", help="posts.json und index.html auf .webp umstellen")
    args = ap.parse_args()

    converted, before, after = [], 0, 0
    for src in sorted(IMAGES.iterdir()):
        if src.suffix.lower() not in EXTS or src.name in SKIP:
            continue
        dst = convert(src)
        before += src.stat().st_size
        after += dst.stat().st_size
        converted.append(src)
        print(f"{src.name:35s} {src.stat().st_size/1e6:5.2f} MB -> {dst.name} {dst.stat().st_size/1e6:5.2f} MB")

    print(f"\nGesamt: {before/1e6:.1f} MB -> {after/1e6:.1f} MB")
    if args.update_refs:
        update_refs(converted)


if __name__ == "__main__":
    main()
