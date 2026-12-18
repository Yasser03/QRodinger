#!/usr/bin/env python3
"""Phase portraits: companion renders of the Revival States stills.

Same engine, same parameters, same psi as the registered stills
(HarmonicRevival, N=128, 56 modes, same source portrait, same six
phases) — only the portrait changes: pipeschrod_td.phase.domain_color
maps arg(psi) -> hue and |psi| -> log-contour brightness, revealing
the phase structure the thermal |psi|**2 stills discard.
"""
import numpy as np, os, sys
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from pipeschrod_td.revival import HarmonicRevival
from pipeschrod_td.phase import domain_color

if len(sys.argv) < 2:
    sys.exit("usage: phase_portraits.py <source-image> [output-dir]")
SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "stills")
N, S = 128, 1500
A = np.asarray(Image.open(SRC).convert("RGB").resize((N, N), Image.LANCZOS)).astype(float) / 255.0
HR = HarmonicRevival.legacy(A.mean(axis=2), modes=56)
print("smoke check, full-period fidelity:", round(HR.fidelity(1.0), 3))
PHASES = [0.00, 0.17, 0.25, 0.38, 0.50, 0.75]
for i, frac in enumerate(PHASES, 1):
    rgb = domain_color(HR.state(frac))
    f = f"{OUT}/RV-{i:02d}-phase-portrait.png"
    Image.fromarray(rgb).resize((S, S), Image.LANCZOS).save(f)
    print("done", f)
