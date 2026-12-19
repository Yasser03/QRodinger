"""QRodinger commission builder (Phase 5 — productisation).

Turns a customer's photo into a complete, self-describing delivery
folder:

    <out>/
      scattering/  six variants (beams x palette) — the buyer chooses
      revival/     six Revival States stills (validated engine) at
                   the standard phases + six phase-portrait companions
      vault/       the .qrvault container, if --vault is given
      traits.json  every file's SHA-256, engine parameters, the
                   scattering fingerprint and the Revival capture
      DELIVERY.md  what everything is, print guidance, honest claims

Usage:
    qrodinger-commission PHOTO --slug jane-wedding --out orders/jane
    qrodinger-commission PHOTO --slug jane-wedding --out orders/jane \
        --products revival --vault --passphrase -

The passphrase follows vault.py's convention: "-" prompts without
echo. Scattering runs at the defined resolution (N=160); see
docs/validation-2026-12-18.md for what may and may not be claimed.
"""
import argparse
import hashlib
import json
import os
from datetime import date

import numpy as np
from PIL import Image

from pipeschrod_td.phase import domain_color, thermal_density
from pipeschrod_td.revival import HarmonicRevival

from .art.scattering import render_variants
from .fingerprint import quantum_fingerprint

PHASES = (0.00, 0.17, 0.25, 0.38, 0.50, 0.75)


def _sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def build_revival(photo, outdir, size=1500, modes=100, grid=1024):
    """Six stills + six phase portraits from the validated engine."""
    os.makedirs(outdir, exist_ok=True)
    img = Image.open(photo).convert("RGB").resize((256, 256), Image.LANCZOS)
    lum = np.asarray(img).astype(float).mean(axis=2) / 255.0
    eng = HarmonicRevival(lum, modes=modes, grid=grid)
    made = []
    for i, frac in enumerate(PHASES, 1):
        name = f"RV-{i:02d}-phase-{frac:.2f}.png"
        rgb = thermal_density(eng.density(frac))
        Image.fromarray(rgb).resize((size, size), Image.LANCZOS).save(
            os.path.join(outdir, name))
        made.append(name)
        pname = f"RV-{i:02d}-phase-{frac:.2f}-portrait.png"
        rgb = domain_color(eng.state(frac))
        Image.fromarray(rgb).resize((size, size), Image.LANCZOS).save(
            os.path.join(outdir, pname))
        made.append(pname)
    info = {"engine": "PipeSchrod-TD HarmonicRevival (validated)",
            "modes_per_axis": eng.M, "extent": round(eng.extent, 2),
            "grid": eng.N, "gram_error": round(eng.gram_error, 4),
            "capture": round(eng.capture, 4), "phases": list(PHASES)}
    return made, info


LUMINOUS_DEFAULT = ("wavefront", "silk", "mandala", "trails")


def build_luminous(photo, outdir, slug, styles=LUMINOUS_DEFAULT, variations=1,
                   size=2000):
    """Luminous pieces seeded by the photo's own bytes (variation i adds
    "#i" to the seed). Returns (file names, list of params)."""
    from .art.luminous import STYLES, render

    os.makedirs(outdir, exist_ok=True)
    with open(photo, "rb") as f:
        data = f.read()
    made, params = [], []
    for style in styles:
        if style not in STYLES:
            raise ValueError(f"unknown luminous style {style!r}")
        for i in range(variations):
            seed = data if i == 0 else data + f"#{i}".encode()
            img, p = render(style, seed, size=size, photo=photo)
            name = f"{slug}-{style}-{i + 1}.png"
            img.save(os.path.join(outdir, name))
            made.append(name)
            params.append({"file": name, **p})
    return made, params


def build_delivery(photo, slug, out, products=("scattering", "revival"),
                   size=1500, vault_passphrase=None, nlines=2400,
                   styles=LUMINOUS_DEFAULT, variations=1):
    os.makedirs(out, exist_ok=True)
    traits = {"slug": slug, "date": date.today().isoformat(),
              "source_sha256": _sha256(photo), "files": {}}
    sections = []

    if "scattering" in products:
        sdir = os.path.join(out, "scattering")
        made = render_variants(photo, sdir, slug, S=size, nlines=nlines)
        traits["scattering"] = {
            "engine": "PipeSchrod-TD scattering (split-operator FFT)",
            "grid": 160, "steps": 760, "dt": 0.055, "k": 0.55,
            "fingerprint": quantum_fingerprint(photo),
            "variants": made}
        for f in made:
            traits["files"][f"scattering/{f}"] = _sha256(os.path.join(sdir, f))
        sections.append(
            "## Scattering Art — six variants\n\n"
            "Your photo became a quantum terrain; wavepackets crossed "
            "it and their probability current drew the threads. The "
            "source does not survive in the image — it set the terrain "
            "and the colours. Choose the one variant you love for "
            "printing; the others are yours to keep as digital files.\n")

    if "revival" in products:
        rdir = os.path.join(out, "revival")
        made, info = build_revival(photo, rdir, size=size)
        traits["revival"] = info
        for f in made:
            traits["files"][f"revival/{f}"] = _sha256(os.path.join(rdir, f))
        sections.append(
            "## Revival States — six stills + phase portraits\n\n"
            "Your photo as a quantum state of a harmonic oscillator, "
            f"evolved exactly within a {info['modes_per_axis']**2:,}-mode "
            f"subspace that captures {info['capture'] * 100:.1f}% of the "
            "image. At half the period the state is the point-reflected "
            "photo; at the full period it revives. Each still's "
            "companion phase portrait shows the wavefunction's phase "
            "structure the density hides.\n")

    if "luminous" in products:
        ldir = os.path.join(out, "luminous")
        made, plist = build_luminous(photo, ldir, slug, styles, variations,
                                     size=max(size, 2000))
        traits["luminous"] = plist
        for f in made:
            traits["files"][f"luminous/{f}"] = _sha256(os.path.join(ldir, f))
        sections.append(
            "## Luminous — your photo as light\n\n"
            "Each piece is a solution of Schrödinger's equation displayed "
            "as light: the Wavefront Portrait is a matter wave propagated "
            "through your photo (its wavefronts are the lines; they glow "
            "with your photo's own brightness), Silk Current is the "
            "probability current over your photo, and the other styles are "
            "exact quantum states whose parameters your photo selects. The "
            "parameters of every piece are recorded in `traits.json`.\n")

    if vault_passphrase is not None:
        from . import vault as vmod  # needs the "vault" extra (cryptography)
        vdir = os.path.join(out, "vault")
        os.makedirs(vdir, exist_ok=True)
        box = os.path.join(vdir, f"{slug}.qrvault")
        fp, sha, _ = vmod.encrypt(photo, vault_passphrase, box)
        traits["vault"] = {"file": f"vault/{slug}.qrvault",
                           "fingerprint": fp, "photo_sha256": sha}
        traits["files"][f"vault/{slug}.qrvault"] = _sha256(box)
        sections.append(
            "## Your Vault\n\n"
            "The original photo, sealed with AES-256-GCM. The key "
            "comes from your passphrase plus the artwork's "
            "fingerprint. **The passphrase is the security** — use a "
            "long one (four random words or more) and keep it safe: "
            "there is no recovery. Keep the .qrvault file backed up; "
            "the artwork alone can never restore the photo. Full "
            "format and opening instructions: the QRodinger Vault "
            "README in the public repository.\n")

    with open(os.path.join(out, "traits.json"), "w") as f:
        json.dump(traits, f, indent=2)

    delivery = (
        f"# Your QRodinger commission — {slug}\n\n"
        f"Made {traits['date']} from your photo "
        f"(SHA-256 {traits['source_sha256'][:16]}…). Every file's "
        "SHA-256 is recorded in `traits.json`, so what you received "
        "can always be verified.\n\n"
        + "\n".join(sections)
        + "## Printing\n\n"
        f"Artwork files are {size}×{size} px: crisp up to about "
        "13 cm at 300 dpi, or 25 cm at 150 dpi (a normal viewing "
        "distance for a framed piece). For larger prints, ask us "
        "about a high-resolution re-render before ordering.\n\n"
        "## The honest physics line\n\n"
        "These are classical computer simulations of Schrödinger's "
        "equation — no quantum hardware is involved. Parameters and "
        "measured accuracy figures are in `traits.json` and in the "
        "public validation report (docs/validation-2026-12-18.md in "
        "the QRodinger repository).\n")
    with open(os.path.join(out, "DELIVERY.md"), "w") as f:
        f.write(delivery)
    return traits


def main(argv=None):
    ap = argparse.ArgumentParser(description="QRodinger commission builder")
    ap.add_argument("photo")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--products", default="scattering,revival",
                    help="comma list: scattering, revival, luminous")
    ap.add_argument("--styles", default=",".join(LUMINOUS_DEFAULT),
                    help="luminous styles (comma list; see qrodinger-art)")
    ap.add_argument("--variations", type=int, default=1,
                    help="luminous variations per style (colourways)")
    ap.add_argument("--size", type=int, default=1500)
    ap.add_argument("--vault", action="store_true",
                    help="also seal the photo into a Vault container")
    ap.add_argument("--passphrase", default=None,
                    help="'...' or '-' to prompt (required with --vault)")
    args = ap.parse_args(argv)
    passphrase = None
    if args.vault:
        if args.passphrase is None:
            ap.error("--vault needs --passphrase ('-' prompts safely)")
        if args.passphrase == "-":
            import getpass
            passphrase = getpass.getpass("Vault passphrase: ")
        else:
            passphrase = args.passphrase
    traits = build_delivery(args.photo, args.slug, args.out,
                            products=tuple(p.strip() for p in
                                           args.products.split(",")),
                            size=args.size,
                            vault_passphrase=passphrase,
                            styles=tuple(s.strip() for s in args.styles.split(",")),
                            variations=args.variations)
    print(f"delivery ready in {args.out}: "
          f"{len(traits['files'])} files, traits.json + DELIVERY.md")


if __name__ == "__main__":
    main()
