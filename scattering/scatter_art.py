#!/usr/bin/env python3
"""Scattering Art v2: full-coverage quantum scattering. Two wavepackets
(horizontal + vertical) cross the photo's potential terrain; the
combined time-integrated current drives threads across the WHOLE
frame. No photo underlay - the background is the scattering density
itself, tinted by the photo's local colours. The source sets the
terrain and the palette; it does not survive as an image."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from pipeschrod_td.scattering import scattering_field


def scatter_art(src, N=160):
    img = Image.open(src).convert("RGB").resize((N, N), Image.LANCZOS)
    a = np.asarray(img).astype(float) / 255.0
    ux, uy, mag, W = scattering_field(a, N)
    return a, ux, uy, mag, W


def bilinear(F, x, y):
    N = F.shape[0]
    x = min(max(x, 0.0), N-1.001); y = min(max(y, 0.0), N-1.001)
    i, j = int(y), int(x); fx, fy = x-j, y-i
    return ((F[i, j]*(1-fx)+F[i, j+1]*fx)*(1-fy) + (F[i+1, j]*(1-fx)+F[i+1, j+1]*fx)*fy)

def _pal_natural(c):
    return c


def _pal_gold(c):
    out = np.empty_like(c)
    out[..., 0] = np.clip(c[..., 0] * 1.12 + 0.08, 0, 1)
    out[..., 1] = np.clip(c[..., 1] * 0.88 + 0.02, 0, 1)
    out[..., 2] = np.clip(c[..., 2] * 0.42, 0, 1)
    return out


def _pal_neon(c):
    mean = c.mean(axis=-1, keepdims=True)
    return np.clip(1.35 * c - 0.25 * mean + 0.04, 0, 1)


def _pal_silver(c):
    lum = c.mean(axis=-1, keepdims=True)
    return np.clip(lum * np.array([0.93, 0.98, 1.06]), 0, 1)


# Display grades only — the physics field is identical whichever
# palette a variant uses (same honesty rule as the phase portraits).
PALETTES = {"natural": _pal_natural, "gold": _pal_gold,
            "neon": _pal_neon, "silver": _pal_silver}


def draw_threads(a, ux, uy, mag, W, palette="natural", S=1500,
                 nlines=2400, seed=5):
    """Draw the thread artwork for a computed field. This is the
    drawing half of render(), parameterised by palette."""
    pal = PALETTES[palette]
    N = a.shape[0]
    rng = np.random.default_rng(seed)
    # background: scattering density tinted by local colour, dark
    dens = np.power(W, 0.65)[..., None]
    local = np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)/255.0
    bg = np.clip(dens * pal(local) * 0.85 + 0.03, 0, 1)
    bg_img = Image.fromarray((bg*255).astype(np.uint8)).resize((S, S), Image.LANCZOS)
    layer = Image.new("RGB", (S, S), (0, 0, 0)); d = ImageDraw.Draw(layer)
    p = (0.3 + W) * (0.35 + 0.65*mag); p /= p.sum()
    idx = rng.choice(N*N, size=nlines, p=p.ravel())
    scale = S / N; step = 0.5
    for s in idx:
        gy0, gx0 = divmod(int(s), N)
        gx, gy = gx0 + rng.uniform(-.5, .5), gy0 + rng.uniform(-.5, .5)
        col = pal(a[min(int(gy), N-1), min(int(gx), N-1)].reshape(1, 1, 3))[0, 0]
        bright = 0.85 + 1.0 * float(col.mean())
        rgb = tuple(int(min(255, v*255*bright)) for v in col)
        wdt = 2 if rng.random() < 0.75 else 3
        pts = [(gx*scale, gy*scale)]
        for _ in range(460):
            vx = bilinear(ux, gx, gy); vy = bilinear(uy, gx, gy)
            gx += vx*step; gy += vy*step
            if not (0 <= gx < N and 0 <= gy < N): break
            pts.append((gx*scale, gy*scale))
        if len(pts) > 10: d.line(pts, fill=rgb, width=wdt)
    glow = layer.filter(ImageFilter.GaussianBlur(3))
    arr = np.asarray(bg_img).astype(float) + np.asarray(layer).astype(float)*0.9 + np.asarray(glow).astype(float)*0.4
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def render(src, name, outdir, S=1500, nlines=2400, seed=5):
    a, ux, uy, mag, W = scatter_art(src)
    out = f"{outdir}/{name}-scatter-art.png"
    draw_threads(a, ux, uy, mag, W, "natural", S, nlines, seed).save(out)
    print(name, "->", out); return out


# The six commission variants (product shape, scattering/README.md):
# beam geometry x display palette. The buyer chooses one.
from pipeschrod_td.scattering import (  # noqa: E402
    CROSS_PACKETS, D_PACKET, H_PACKET, V_PACKET, multi_packet_field)

VARIANTS = [
    ("V1", "cross", "natural", CROSS_PACKETS),
    ("V2", "horizontal", "natural", (H_PACKET,)),
    ("V3", "diagonal", "natural", (D_PACKET,)),
    ("V4", "cross", "gold", CROSS_PACKETS),
    ("V5", "vertical", "neon", (V_PACKET,)),
    ("V6", "horizontal", "silver", (H_PACKET,)),
]


def render_variants(src, outdir, slug, S=1500, nlines=2400, seed=5, N=160):
    """Render all six variants of a photo into outdir; returns the
    list of file names. Fields are computed once per distinct beam
    geometry and shared across palettes."""
    img = Image.open(src).convert("RGB").resize((N, N), Image.LANCZOS)
    a = np.asarray(img).astype(float) / 255.0
    fields = {}
    made = []
    os.makedirs(outdir, exist_ok=True)
    for tag, beams, palette, packets in VARIANTS:
        if packets not in fields:
            fields[packets] = multi_packet_field(a, N, packets)
        ux, uy, mag, W = fields[packets]
        name = f"{slug}-{tag}-{beams}-{palette}.png"
        draw_threads(a, ux, uy, mag, W, palette, S, nlines, seed).save(
            os.path.join(outdir, name))
        made.append(name)
        print(tag, beams, palette, "->", name)
    return made



def main():
    import argparse
    ap = argparse.ArgumentParser(description="QRodinger Scattering Art")
    ap.add_argument("source", help="source image (sets terrain + palette)")
    ap.add_argument("output", help="output PNG path")
    ap.add_argument("--name", default="piece")
    args = ap.parse_args()
    outdir = os.path.dirname(os.path.abspath(args.output))
    render(args.source, os.path.splitext(os.path.basename(args.output))[0], outdir)


if __name__ == "__main__":
    main()
