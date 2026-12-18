#!/usr/bin/env python3
"""Quantum Revival v3 — harmonic-oscillator eigenbasis expansion
(legacy configuration; see pipeschrod_td.revival for the validated
defaults and docs/validation-2026-12-18.md for measured residuals).
Hermite functions via the stable three-term recurrence.
t=pi -> point-reflected state; t=2pi -> revival."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

import sys
SRC = sys.argv[1] if len(sys.argv) > 1 else "source.png"
OUT = sys.argv[2] if len(sys.argv) > 2 else "revival.mp4"
S, N, FPS, M = 900, 128, 24, 56
img = Image.open(SRC).convert("RGB").resize((N, N), Image.LANCZOS)
A = np.asarray(img).astype(float) / 255.0
LUM = A.mean(axis=2)
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from pipeschrod_td.revival import HarmonicRevival, overlap as ov
HR = HarmonicRevival.legacy(LUM, modes=M)
C, Phi = HR.C, HR.Phi
captured = float((np.abs(C) ** 2).sum())
print(f"modes {M}x{M}={M*M}, norm captured: {captured:.3f}")
E = HR.E
frames_t = np.linspace(0, 2 * np.pi, 230)
states = [HR.density(t / (2 * np.pi)) for t in frames_t]
psi_trunc = HR.state(0.0)
mid_state = HR.state(0.5)
print(f"t=pi vs reflected initial: {ov(mid_state, psi_trunc[::-1, ::-1]):.3f}")
print(f"t=2pi vs initial: {ov(HR.state(1.0), psi_trunc):.3f}")
frames = []
def frame_from(dens, text=None):
    ratio = np.sqrt(dens / (dens.max() + 1e-12))
    q = ratio
    im = np.stack([np.clip(1.9 * q - 0.22, 0, 1),
                   np.clip(1.55 * q - 0.52, 0, 1),
                   np.clip(1.25 * q - 0.82, 0, 1) + 0.35 * q ** 2], axis=-1)
    im = np.clip(im, 0, 1)
    pil = Image.fromarray((im * 255).astype(np.uint8)).resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
    if text:
        d = ImageDraw.Draw(pil)
        try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 29)
        except Exception: font = ImageFont.load_default()
        d.text((36, S - 58), text, fill=(255, 255, 255), font=font)
    return cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)
photo = Image.open(SRC).convert("RGB").resize((S, S), Image.LANCZOS)
for _ in range(44): frames.append(cv2.cvtColor(np.asarray(photo), cv2.COLOR_RGB2BGR))
mid = len(states) // 2
for i, st in enumerate(states):
    txt = None
    if i == int(len(states) * 0.22): txt = "Dispersing into interference fringes"
    if i == mid: txt = "Half period - the photo returns, inverted"
    frames.append(frame_from(st, txt))
    if i == mid:
        for _ in range(18): frames.append(frame_from(st, "Half period - the photo returns, inverted"))
for _ in range(56): frames.append(frame_from(states[-1], "Full period - Quantum Revival"))
vw = cv2.VideoWriter(OUT, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (S, S))
for f in frames: vw.write(f)
vw.release()
print("frames:", len(frames), "seconds:", round(len(frames) / FPS, 1), "->", OUT, os.path.getsize(OUT) // 1024, "KB")
