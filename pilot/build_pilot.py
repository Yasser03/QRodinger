#!/usr/bin/env python3
"""Build the QRodinger 'Eigenstate' NFT pilot set: 12 pieces.

Reuses the machinery in the repository's qrodinger.py:
hash_to_potential (SHA-256 -> Cornell), solve_schrodinger (PipeSchrod FGH),
build_matrix (level H), protected_mask, and the modulation ladder idea from
generate(). Adds: a coloured render variant, a strict OpenCV check
(cv2.QRCodeDetector only, no Aruco fallback), 1200x1200 output, traits and
a contact sheet.

Usage: build_pilot.py [--out DIR]   (default: this script's directory,
which writes pieces/, traits.csv, traits.md and contact-sheet.png there)
"""

import argparse
import csv
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import qrodinger as q

_ap = argparse.ArgumentParser()
_ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
OUT = _ap.parse_args().out
os.makedirs(os.path.join(OUT, "pieces"), exist_ok=True)
FINAL = 1200
STRENGTHS = (1.0, 0.8, 0.6, 0.4, 0.2, 0.0)

PALETTES = [
    ("black", (0, 0, 0)),
    ("deep indigo", (35, 30, 95)),
    ("burgundy", (110, 15, 35)),
    ("forest green", (18, 70, 38)),
    ("plum", (85, 25, 80)),
    ("dark teal", (0, 75, 80)),
    ("charcoal blue", (35, 50, 75)),
    ("bronze-brown", (105, 65, 25)),
    ("midnight purple", (55, 20, 85)),
    ("deep crimson", (140, 10, 30)),
    ("slate", (60, 68, 80)),
    ("espresso", (55, 35, 25)),
]
BLACK = ("black", (0, 0, 0))


def payload_for(i):
    return (
        f"QRodinger #{i:03d} \u2014 Eigenstate pilot collection \u00b7 "
        f"Artist: Yasser Mustafa \u00b7 "
        f"https://github.com/Yasser03/QRodinger"
    )


def strict_decode(img):
    """Decode with cv2.QRCodeDetector ONLY (the strict decoder)."""
    import cv2

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    arr = cv2.imdecode(np.frombuffer(buf.getvalue(), dtype=np.uint8), cv2.IMREAD_COLOR)
    if arr is None:
        return None
    text, _, _ = cv2.QRCodeDetector().detectAndDecode(arr)
    return text or None


def count_nodes(alpha, b, mass, state):
    """Count radial nodes (interior zero crossings) of bound state `state`
    by re-running the same PipeSchrod pipeline solve_schrodinger uses and
    inspecting psi itself (solve_schrodinger returns only |psi|^2)."""
    from pipeschrod import PipeSchrod
    from pipeschrod.steps import Cornell, Grid, Solve

    pipe = (
        PipeSchrod(m1=mass, m2=mass)
        >> Cornell(alpha=alpha, b=b)
        >> Grid(N=200, rmax=20.0)
        >> Solve("FGH")
    )
    psi = np.asarray(pipe.result.bound_psi[state], dtype=float)
    signs = np.sign(psi[1:])  # skip the r=0 boundary point
    signs = signs[signs != 0]
    return int(np.sum(signs[1:] != signs[:-1]))


def render_colored(matrix, r_grid, density, strength, rgb, cell):
    """render_qr's module loop, with a palette colour instead of black and
    no photo underlay. Protected modules are drawn full-size, as in the
    original."""
    n = len(matrix)
    quiet = 4
    size = (n + 2 * quiet) * cell
    img = Image.new("RGB", (size, size), "white")
    draw = ImageDraw.Draw(img)
    protected = q.protected_mask(n)
    centre = (n - 1) / 2.0
    max_dist = np.hypot(centre, centre)
    rmax = float(r_grid[-1])
    max_shrink = 0.55
    for r in range(n):
        for c in range(n):
            if not matrix[r][c]:
                continue
            x = (c + quiet) * cell
            y = (r + quiet) * cell
            if protected[r, c] or strength == 0:
                draw.rectangle([x, y, x + cell - 1, y + cell - 1], fill=rgb)
                continue
            dist = np.hypot(r - centre, c - centre) / max_dist
            w = float(np.interp(dist * rmax, r_grid, density))
            frac = 1.0 - strength * max_shrink * (1.0 - w)
            frac = max(frac, 0.35)
            side = cell * frac
            off = (cell - side) / 2.0
            draw.rectangle(
                [x + off, y + off, x + off + side - 1, y + off + side - 1], fill=rgb
            )
    return img


def to_final(img, n):
    """Centre the rendered QR on a 1200x1200 white canvas. The render was
    made with cell = FINAL // (n+8), so modules stay perfectly uniform;
    the leftover margin is plain white (extra quiet zone)."""
    canvas = Image.new("RGB", (FINAL, FINAL), "white")
    off = (FINAL - img.width) // 2
    canvas.paste(img, (off, off))
    return canvas


def build_piece(i):
    payload = payload_for(i)
    alpha, b, mass = q.hash_to_potential(payload)
    # bound-state count first (state 0 always exists), then clamp the state
    _, _, energies = q.solve_schrodinger(alpha, b, mass, state=0)
    n_bound = len(energies)
    assigned = (i - 1) % 4
    state = min(assigned, n_bound - 1)
    r_grid, density, energies = q.solve_schrodinger(alpha, b, mass, state=state)
    nodes = count_nodes(alpha, b, mass, state)
    matrix, version = q.build_matrix(payload)  # error-correction level H
    n = len(matrix)
    cell = FINAL // (n + 8)

    name, rgb = PALETTES[i - 1]
    used_palette, strength_used, final_img = name, None, None
    for palette_name, palette_rgb in ((name, rgb), BLACK):
        for strength in STRENGTHS:
            img = to_final(
                render_colored(matrix, r_grid, density, strength, palette_rgb, cell), n
            )
            if q._norm(strict_decode(img)) == q._norm(payload):
                used_palette, strength_used, final_img = palette_name, strength, img
                break
        if final_img is not None:
            break
    if final_img is None:
        raise RuntimeError(f"piece {i:03d}: no render passed strict decode")
    if used_palette != name:
        used_palette = f"black (fallback; '{name}' failed)"

    path = f"{OUT}/pieces/qrodinger-{i:03d}.png"
    final_img.save(path)
    return {
        "piece": i,
        "file": f"qrodinger-{i:03d}.png",
        "payload": payload,
        "version": version,
        "state_assigned": assigned,
        "state": state,
        "nodes": nodes,
        "alpha": alpha,
        "b": b,
        "mass": mass,
        "n_bound": n_bound,
        "energies": [float(e) for e in energies[:5]],
        "modulation": strength_used,
        "palette": used_palette,
        "verified": True,
        "path": path,
    }


def main():
    rows = []
    for i in range(1, 13):
        t = build_piece(i)
        rows.append(t)
        e = t["energies"] + [float("nan")] * (5 - len(t["energies"]))
        print(
            f"#{t['piece']:03d} state {t['state']} (assigned "
            f"{t['state_assigned']}) nodes {t['nodes']} "
            f"alpha {t['alpha']:.4f} b {t['b']:.4f} bound {t['n_bound']} "
            f"mod {t['modulation']:.0%} palette {t['palette']} "
            f"verified {t['verified']}"
        )

    # ---- traits.csv ------------------------------------------------------
    with open(f"{OUT}/traits.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "piece",
                "file",
                "state_assigned",
                "state_used",
                "nodes",
                "alpha",
                "b",
                "bound_states",
                "E1_GeV",
                "E2_GeV",
                "E3_GeV",
                "E4_GeV",
                "E5_GeV",
                "modulation_pct",
                "palette",
                "decode_verified",
            ]
        )
        for t in rows:
            e = [f"{x:.4f}" for x in t["energies"]]
            e += [""] * (5 - len(e))
            w.writerow(
                [
                    f"{t['piece']:03d}",
                    t["file"],
                    t["state_assigned"],
                    t["state"],
                    t["nodes"],
                    f"{t['alpha']:.4f}",
                    f"{t['b']:.4f}",
                    t["n_bound"],
                    *e,
                    f"{t['modulation']:.0%}",
                    t["palette"],
                    "yes" if t["verified"] else "no",
                ]
            )

    # ---- traits.md -------------------------------------------------------
    lines = [
        "# QRodinger — Eigenstate Pilot Set: Traits",
        "",
        (
            "12 pieces, each a level-H QR code painted by |ψ|² of a bound "
            "state of the Cornell potential derived from its own payload "
            "(SHA-256). Every piece was verified with the strict OpenCV "
            "decoder (cv2.QRCodeDetector) decoding the final 1200×1200 PNG "
            "back to its exact payload."
        ),
        "",
        (
            "| # | State used (assigned) | Nodes | α | b | Bound states "
            "| E1–E5 (GeV) | Modulation | Palette | Verified |"
        ),
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for t in rows:
        es = ", ".join(f"{x:.4f}" for x in t["energies"])
        lines.append(
            f"| {t['piece']:03d} | {t['state']} ({t['state_assigned']}) "
            f"| {t['nodes']} | {t['alpha']:.4f} | {t['b']:.4f} "
            f"| {t['n_bound']} | {es} | {t['modulation']:.0%} "
            f"| {t['palette']} | yes |"
        )
    lines += ["", "Payloads (each piece's QR decodes to exactly this):", ""]
    for t in rows:
        lines.append(f"- **#{t['piece']:03d}** — {t['payload']}")
    lines += [
        "",
        (
            "Fingerprint energies include the rest masses "
            "(m₁ = m₂ from the payload hash), as reported by "
            "PipeSchrod's FGH solver — the same convention as the "
            "QRodinger README."
        ),
        "",
    ]
    with open(f"{OUT}/traits.md", "w") as f:
        f.write("\n".join(lines))

    # ---- contact sheet (3 x 4) -------------------------------------------
    thumb, label_h, pad = 380, 34, 12
    sheet_w = 3 * thumb + 4 * pad
    sheet_h = 4 * (thumb + label_h) + 5 * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22
        )
    except OSError:
        font = ImageFont.load_default()
    for idx, t in enumerate(rows):
        r, c = divmod(idx, 3)
        x = pad + c * (thumb + pad)
        y = pad + r * (thumb + label_h + pad)
        img = Image.open(t["path"]).resize((thumb, thumb), Image.LANCZOS)
        sheet.paste(img, (x, y))
        label = f"#{t['piece']:03d}"
        bbox = draw.textbbox((0, 0), label, font=font)
        draw.text(
            (x + (thumb - (bbox[2] - bbox[0])) // 2, y + thumb + 6),
            label,
            fill=(0, 0, 0),
            font=font,
        )
    sheet.save(f"{OUT}/contact-sheet.png")
    print("contact sheet:", sheet.size)
    print("DONE — 12 pieces built")


if __name__ == "__main__":
    main()
