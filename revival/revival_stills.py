#!/usr/bin/env python3
"""Revival States: stills harvested from the quantum revival evolution
of a photo (harmonic eigenbasis). Each still is labelled by its phase."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from math import factorial
import os

SRC = "/home/hatch/workspace/user/media_library/image/tinywow_profile_photo_52014113.png"
OUT = "/home/hatch/workspace/qrodinger/flow/revival-stills"
os.makedirs(OUT, exist_ok=True)
N, M, S = 128, 56, 1500
img = Image.open(SRC).convert("RGB").resize((N, N), Image.LANCZOS)
A = np.asarray(img).astype(float) / 255.0
psi0 = np.sqrt(np.clip(A.mean(axis=2), 0, None)); psi0 /= np.sqrt((psi0 ** 2).sum())
u = np.linspace(-3.4, 3.4, N)
Phi = np.zeros((N, M))
Phi[:, 0] = np.pi ** -0.25 * np.exp(-u ** 2 / 2)
Phi[:, 1] = np.sqrt(2) * u * Phi[:, 0]
for n in range(1, M - 1):
    Phi[:, n + 1] = np.sqrt(2.0 / (n + 1)) * u * Phi[:, n] - np.sqrt(n / (n + 1.0)) * Phi[:, n - 1]
Phi /= np.sqrt((Phi ** 2).sum(axis=0, keepdims=True))
C = Phi.T @ psi0 @ Phi
n_idx = np.arange(M); E = (n_idx[:, None] + n_idx[None, :]).astype(float)

def render(dens):
    q = np.sqrt(dens / (dens.max() + 1e-12))
    im = np.stack([np.clip(1.9 * q - 0.22, 0, 1), np.clip(1.55 * q - 0.52, 0, 1),
                   np.clip(1.25 * q - 0.82, 0, 1) + 0.35 * q ** 2], axis=-1)
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((S, S), Image.LANCZOS)

PHASES = [(0.00, "t=0 - the encoded photo"), (0.17, "t=T/6 - dispersing"),
          (0.25, "t=T/4 - maximum focus"), (0.38, "t=3T/8 - fringe field"),
          (0.50, "t=T/2 - inverted return"), (0.75, "t=3T/4 - refocusing")]
files = []
for i, (frac, label) in enumerate(PHASES, 1):
    dens = np.abs(Phi @ (C * np.exp(-1j * E * 2 * np.pi * frac)) @ Phi.T) ** 2
    f = f"{OUT}/RV-{i:02d}-phase-{frac:.2f}.png"
    render(dens).save(f); files.append((f, f"RV-{i:02d}  {label}"))
    print("done", f)
try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
except Exception: font = ImageFont.load_default()
W, pad, lab = 430, 12, 32
sheet = Image.new("RGB", (W * 3 + pad * 4, (W + lab) * 2 + pad * 3), "white")
d = ImageDraw.Draw(sheet)
for i, (f, t) in enumerate(files):
    r, c = divmod(i, 3)
    x = pad + c * (W + pad); y = pad + r * (W + lab + pad)
    sheet.paste(Image.open(f).resize((W, W), Image.LANCZOS), (x, y))
    d.text((x + 4, y + W + 7), t, fill=(0, 0, 0), font=font)
sheet.save(f"{OUT}/revival-stills-sheet.png"); print("sheet done")
