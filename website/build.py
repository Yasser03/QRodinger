#!/usr/bin/env python3
"""Build the website's public assets from the repository.

- Low-resolution, watermarked JPEG previews of registered pieces
  (website/assets/previews/). The site never ships a full-resolution
  artwork: previews are 640 px (prints need 1500+ px) and carry a
  visible mark, so they demonstrate value without being a usable file.
- A copy of registry/registry.json (website/data/registry.json) so the
  Verify page and the registry stay one source of truth.

Run from the repository root:  uv run python website/build.py
"""

import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "website" / "assets" / "previews"
SIZE = 640
MARK = "QRödinger preview"

# (preview name, source path relative to the repo root)
PIECES = [
    ("sc-02-starry-night", "scattering/pieces/scatter-02-starry-night.png"),
    ("sc-03-great-wave", "scattering/pieces/scatter-03-great-wave.png"),
    ("sc-05-water-lilies", "scattering/pieces/scatter-05-water-lilies.png"),
    ("sc-06-the-scream", "scattering/pieces/scatter-06-the-scream.png"),
    ("v1-cross-natural", "scattering/variants/V1-cross-natural.png"),
    ("v2-horizontal-natural", "scattering/variants/V2-horizontal-natural.png"),
    ("v3-diagonal-natural", "scattering/variants/V3-diagonal-natural.png"),
    ("v4-cross-gold", "scattering/variants/V4-cross-gold.png"),
    ("v5-vertical-neon", "scattering/variants/V5-vertical-neon.png"),
    ("v6-horizontal-silver", "scattering/variants/V6-horizontal-silver.png"),
    ("rv-01", "revival/stills/RV-01-phase-0.00.png"),
    ("rv-03", "revival/stills/RV-03-phase-0.25.png"),
    ("rv-05", "revival/stills/RV-05-phase-0.50.png"),
    ("rv-03-portrait", "revival/stills/RV-03-phase-portrait.png"),
    ("cl-02-starry-night", "classics/pieces/classics-02-starry-night.png"),
    ("es-003", "pilot/pieces/qrodinger-003.png"),
    ("es-006", "pilot/pieces/qrodinger-006.png"),
    ("es-010", "pilot/pieces/qrodinger-010.png"),
    ("card-sample", "examples/sample_business_card_qr.png"),
]
# QR pieces keep their mark in the quiet zone so they still scan.
QR = {"es-003", "es-006", "es-010", "card-sample"}


def _font(px):
    for name in ("DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default()


def preview(src, dst, qr=False):
    img = Image.open(src).convert("RGB")
    img.thumbnail((SIZE, SIZE), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    font = _font(max(12, img.width // 34))
    w, h = img.size
    tw = d.textlength(MARK, font=font)
    if qr:  # bottom quiet zone, small grey: leaves the code scannable
        d.text(((w - tw) / 2, h - font.size * 1.6), MARK, font=font,
               fill=(120, 120, 120, 255))
    else:  # diagonal band across the middle
        band = Image.new("RGBA", (int(tw * 1.4), int(font.size * 2.2)), (0, 0, 0, 0))
        bd = ImageDraw.Draw(band)
        bd.text((tw * 0.2, font.size * 0.5), MARK, font=font,
                fill=(255, 255, 255, 120))
        band = band.rotate(28, expand=True, resample=Image.BICUBIC)
        for fx, fy in ((0.5, 0.5), (0.18, 0.2), (0.82, 0.8)):
            img.paste(band, (int(w * fx - band.width / 2),
                             int(h * fy - band.height / 2)), band)
    img.save(dst, "JPEG", quality=78, optimize=True, progressive=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rel in PIECES:
        preview(ROOT / rel, OUT / f"{name}.jpg", qr=name in QR)
    shutil.copyfile(ROOT / "registry" / "registry.json",
                    ROOT / "website" / "data" / "registry.json")
    n = len(json.loads((ROOT / "website/data/registry.json").read_text())["records"])
    total = sum(p.stat().st_size for p in OUT.glob("*.jpg"))
    print(f"{len(PIECES)} previews ({total // 1024} KB) + registry ({n} records)")


if __name__ == "__main__":
    main()
