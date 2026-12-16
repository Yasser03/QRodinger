#!/usr/bin/env python3
"""Quantum Revival v3 - exact harmonic-oscillator eigenbasis expansion.
Hermite functions via the stable three-term recurrence; fully discrete
orthonormal convention. t=pi -> point-reflected state; t=2pi -> revival."""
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
psi0 = np.sqrt(np.clip(LUM, 0, None)); psi0 /= np.sqrt((psi0 ** 2).sum())
u = np.linspace(-3.4, 3.4, N)
Phi = np.zeros((N, M))
Phi[:, 0] = np.pi ** -0.25 * np.exp(-u ** 2 / 2)
if M > 1: Phi[:, 1] = np.sqrt(2) * u * Phi[:, 0]
for n in range(1, M - 1):
    Phi[:, n + 1] = np.sqrt(2.0 / (n + 1)) * u * Phi[:, n] - np.sqrt(n / (n + 1.0)) * Phi[:, n - 1]
Phi /= np.sqrt((Phi ** 2).sum(axis=0, keepdims=True))  # discrete orthonormal
C = Phi.T @ psi0 @ Phi
captured = float((np.abs(C) ** 2).sum())
print(f"modes {M}x{M}={M*M}, norm captured: {captured:.3f}")
n_idx = np.arange(M)
E = (n_idx[:, None] + n_idx[None, :]).astype(float)
frames_t = np.linspace(0, 2 * np.pi, 230)
states = [np.abs(Phi @ (C * np.exp(-1j * E * t)) @ Phi.T) ** 2 for t in frames_t]
psi_trunc = Phi @ C @ Phi.T
mid_state = Phi @ (C * np.exp(-1j * E * np.pi)) @ Phi.T
def ov(a, b): return float(abs(np.vdot(a, b)) ** 2 / ((np.abs(a) ** 2).sum() * (np.abs(b) ** 2).sum()))
print(f"t=pi vs reflected initial: {ov(mid_state, psi_trunc[::-1, ::-1]):.3f}")
print(f"t=2pi vs initial: {ov(Phi @ (C * np.exp(-1j * E * 2 * np.pi)) @ Phi.T, psi_trunc):.3f}")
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
