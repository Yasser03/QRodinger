"""Command-line interface: ``qrodinger`` (single card or CSV batch)."""

import argparse
import csv
import os
import re
import sys

from .generate import generate, generate_embed_photo
from .vcard import build_vcard

CARD_FIELDS = ("name", "title", "org", "email", "phone", "url", "location")


def parse_colour(text):
    """'#1e3a5f' or '1e3a5f' -> (30, 58, 95)."""
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", text.strip())
    if not m:
        raise argparse.ArgumentTypeError(f"colour must be hex like #1e3a5f: {text!r}")
    h = m.group(1)
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def _slug(text, fallback):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or fallback


def run_batch(csv_path, out_dir, state=2, colour=(0, 0, 0), svg=False):
    """One verified code per CSV row (columns: any of name, title, org,
    email, phone, url, location, and an optional slug). Writes PNG (and
    SVG) files plus manifest.csv with each card's fingerprint and the
    modulation depth that passed verification. Returns failure count."""
    os.makedirs(out_dir, exist_ok=True)
    rows_out, failures = [], 0
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), 1):
            card = {k: (row.get(k) or "").strip() for k in CARD_FIELDS}
            slug = _slug(row.get("slug") or card["name"], f"card-{i:03d}")
            png = os.path.join(out_dir, f"{slug}.png")
            svg_path = os.path.join(out_dir, f"{slug}.svg") if svg else None
            print(f"[{i}] {slug}")
            ok, strength, energies = generate(
                build_vcard(**card), None, png, state=state, colour=colour,
                svg_output=svg_path,
            )
            failures += not ok
            rows_out.append(
                {
                    "slug": slug,
                    "file": os.path.basename(png),
                    "verified": "yes" if ok else "NO",
                    "modulation_pct": f"{strength:.0%}",
                    **{f"E{k + 1}": f"{e:.4f}" for k, e in enumerate(energies[:5])},
                }
            )
    fields = ["slug", "file", "verified", "modulation_pct", "E1", "E2", "E3", "E4", "E5"]
    with open(os.path.join(out_dir, "manifest.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader()
        w.writerows(rows_out)
    print(f"batch done: {len(rows_out)} cards, {failures} failed -> {out_dir}")
    return failures


def main(argv=None):
    p = argparse.ArgumentParser(
        description="QRödinger — a QR code painted by a wavefunction."
    )
    for field in CARD_FIELDS:
        p.add_argument(f"--{field}", default="",
                       help="mobile phone number" if field == "phone" else None)
    p.add_argument(
        "--photo", default=None, help="optional photo for the halftone centre overlay"
    )
    p.add_argument(
        "--embed-photo",
        default=None,
        metavar="PATH",
        help="embed this photo inside the vCard PHOTO field so "
        "it is saved with the contact (halftone overlay is "
        "disabled in this mode; error correction drops to "
        "M or L and the photo is shrunk until it fits)",
    )
    p.add_argument(
        "--state",
        type=int,
        default=2,
        help="bound state whose |psi|^2 paints the modules "
        "(2 = 2nd excited state, the default — bold nodal "
        "ring, best stress-test robustness; 0 = ground "
        "state; 1, 3, ... = other excited states)",
    )
    p.add_argument("--colour", type=parse_colour, default=(0, 0, 0),
                   help="module colour as hex, e.g. #1e3a5f (default black); "
                   "keep it dark against the white background")
    p.add_argument("--svg", action="store_true",
                   help="also write a print-ready SVG next to the PNG")
    p.add_argument("--batch", metavar="CSV",
                   help="generate one code per CSV row; --output is then a "
                   "directory (manifest.csv is written there)")
    p.add_argument("--output", default="qrodinger_qr.png")
    args = p.parse_args(argv)

    if args.batch:
        out = args.output if args.output != "qrodinger_qr.png" else "qrodinger_batch"
        return 1 if run_batch(args.batch, out, args.state, args.colour, args.svg) else 0

    card = {k: getattr(args, k) for k in CARD_FIELDS}
    if args.embed_photo:
        ok, _info = generate_embed_photo(
            card, args.embed_photo, args.output, state=args.state
        )
        return 0 if ok else 1

    svg_out = os.path.splitext(args.output)[0] + ".svg" if args.svg else None
    ok, _, _ = generate(build_vcard(**card), args.photo, args.output,
                        state=args.state, colour=args.colour, svg_output=svg_out)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
