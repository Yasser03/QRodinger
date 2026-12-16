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

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeschrod_3d.scattering import scattering_field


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

def render(src, name, outdir, S=1500, nlines=2400, seed=5):
    a, ux, uy, mag, W = scatter_art(src)
    N = a.shape[0]; lum = a.mean(axis=2)
    rng = np.random.default_rng(seed)
    # background: scattering density tinted by local colour, dark
    dens = np.power(W, 0.65)[..., None]
    local = np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)/255.0
    bg = np.clip(dens * local * 0.85 + 0.03, 0, 1)
    bg_img = Image.fromarray((bg*255).astype(np.uint8)).resize((S, S), Image.LANCZOS)
    layer = Image.new("RGB", (S, S), (0, 0, 0)); d = ImageDraw.Draw(layer)
    p = (0.3 + W) * (0.35 + 0.65*mag); p /= p.sum()
    idx = rng.choice(N*N, size=nlines, p=p.ravel())
    scale = S / N; step = 0.5
    for s in idx:
        gy0, gx0 = divmod(int(s), N)
        gx, gy = gx0 + rng.uniform(-.5, .5), gy0 + rng.uniform(-.5, .5)
        col = a[min(int(gy), N-1), min(int(gx), N-1)]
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
    out = f"{outdir}/{name}-scatter-art.png"
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(out)
    print(name, "->", out); return out

os.makedirs("/home/hatch/workspace/qrodinger/flow", exist_ok=True)
p1 = render("/home/hatch/workspace/user/media_library/image/tinywow_profile_photo_52014113.png", "yasser", "/home/hatch/workspace/qrodinger/flow")
p2 = render("/home/hatch/workspace/qrodinger/classics-solved/sources/mona-lisa.jpg", "mona", "/home/hatch/workspace/qrodinger/flow")
try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 21)
except Exception: font = ImageFont.load_default()
W = 520
tiles = [Image.open(p).resize((W, W), Image.LANCZOS) for p in (p1, p2)]
S2 = Image.new("RGB", (W*2+30, W+52), "white"); d2 = ImageDraw.Draw(S2)
S2.paste(tiles[0], (10, 10)); S2.paste(tiles[1], (W+20, 10))
d2.text((14, W+18), "Scattering Art - from your portrait", fill=(0,0,0), font=font)
d2.text((W+24, W+18), "Scattering Art - from Mona Lisa", fill=(0,0,0), font=font)
S2.save("/home/hatch/workspace/qrodinger/flow/scatter-art-sheet.png"); print("sheet done")
