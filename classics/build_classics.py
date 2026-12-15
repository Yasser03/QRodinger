#!/usr/bin/env python3
"""Classics, Solved — self-contained builder (repo version).

Six public-domain masterpieces, each solved as its own quantum system
with PipeSchrod (family-selection rule v3.2, inlined below) and repainted
by Style B RGB Superposition (bound states 0/1/2 modulate R/G/B).

Expects the source reproductions in ./sources/ named mona-lisa.jpg,
starry-night.jpg, great-wave.jpg, pearl-earring.jpg, water-lilies.jpg,
the-scream.jpg (public-domain works; source SHA-256 prefixes are recorded
in traits). Writes pieces/, traits.json/csv/md and contact-sheet.png.
"""
import csv, hashlib, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

#!/usr/bin/env python3
"""Eigenphoto family selection v3 (recalibrated).

v2 used a single mean-luminance threshold: almost every real photo is
'dark' (mean 0.23-0.30), so everything landed in Woods-Saxon with fixed
shallow parameters and a flat spectrum.

v3 changes:
1. Six normalised features, not one: brightness, contrast, dynamic range
   (p95-p5), edge density, colourfulness, smoothness.
2. Each family gets a weighted score from the features it physically
   matches; the highest score wins (ties -> Cornell, the classic).
3. Potential parameters are SCALED by the winning features (probe-tuned
   so bound-state counts and E5-E1 spreads actually vary):
   - Cornell: alpha/b from dynamic range & contrast (bound 5-11)
   - Harmonic: omega 0.12-0.30 from brightness (omega 0.5 gave only 2 states)
   - Morse: De 0.4-1.5 from edge density (spread grows with De)
   - Woods-Saxon: V0 0.4-1.0 from darkness (deeper = wider spread)
   - Coulomb: Z barely moves the spectrum in this solver regime, so its
     distinguishing parameter is the mass, set by colourfulness.
"""

def image_stats(path):
    img = Image.open(path).convert("RGB")
    arr = np.asarray(img).astype(float)
    gray = np.asarray(img.convert("L"), dtype=float) / 255.0
    gy, gx = np.gradient(gray)
    p5, p95 = np.percentile(gray, 5), np.percentile(gray, 95)
    R, G, B = arr[..., 0], arr[..., 1], arr[..., 2]
    rg, yb = R - G, 0.5 * (R + G) - B
    cf = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))
    return {
        "mean": float(gray.mean()),
        "std": float(gray.std()),
        "dyn_range": float(p95 - p5),
        "edge": float(np.mean(np.hypot(gx, gy))),
        "colourfulness": cf,
    }

def _clip(x): return float(np.clip(x, 0.0, 1.0))

def select_family(stats):
    # Normalisers recalibrated v3.1 from a 7-image test set: v3's edge
    # normaliser (0.22) made Morse unreachable (real edge means are
    # 0.002-0.04) and Cornell's 2*D term dominated everything (most
    # photos have wide dynamic range). Coulomb's CF scale is /70 so
    # only genuinely vivid images (CF 80+) saturate it.
    B = _clip(stats["mean"] / 0.65)              # brightness, photos rarely exceed 0.65 mean
    C = _clip(stats["std"] / 0.30)               # contrast
    D = _clip(stats["dyn_range"] / 0.90)         # dynamic range
    G = _clip(stats["edge"] / 0.06)              # edge density / sharpness
    CF = _clip(stats["colourfulness"] / 70.0)    # colourfulness
    K = 1.0 - _clip(stats["mean"] / 0.50)        # darkness (steeper scale)
    S = 1.0 - C                                  # smoothness
    scores = {
        "Harmonic":    2.0 * B + 1.5 * S + 0.5 * (1 - G),
        "WoodsSaxon":  2.0 * K + 1.5 * S + 0.5 * D,
        "Morse":       2.0 * G + 1.5 * C,
        "Coulomb":     2.6 * CF + 0.5 * B,
        "Cornell":     1.2 * D + 0.8 * C + 0.4 * CF + 0.3,  # +0.3 classic base; still rarest in tests
    }
    family = max(scores, key=lambda k: (scores[k], k == "Cornell"))
    # Margin rule (v3.2): if a cleaner-spectrum family is within 0.15 of
    # the top score, it wins. Cornell/Harmonic spectra are wide and
    # varied; Woods-Saxon/Morse are middling; Coulomb's is dense and
    # flat (true Rydberg-like accumulation, but a weak fingerprint).
    # This flipped the test portrait from Coulomb (2.10) to Harmonic
    # (2.09) -- a coin-flip the flat spectrum shouldn't win.
    for cand in ("Cornell", "Harmonic", "WoodsSaxon", "Morse", "Coulomb"):
        if scores[cand] >= scores[family] - 0.15:
            family = cand
            break
    return family, scores, {"B": B, "C": C, "D": D, "G": G, "CF": CF, "K": K, "S": S}

def build_potential(family, stats, feats):
    from pipeschrod.steps import Cornell, Coulomb, Harmonic, Morse, WoodsSaxon
    if family == "Cornell":
        alpha = 0.30 + 0.40 * feats["D"]; b = 0.10 + 0.15 * feats["C"]
        return Cornell(alpha=alpha, b=b), {"alpha": round(alpha, 3), "b": round(b, 3)}, 1.0 + 4.0 * stats["mean"]
    if family == "Harmonic":
        omega = 0.12 + 0.18 * feats["B"]
        return Harmonic(omega=omega, mass=1.0), {"omega": round(omega, 3)}, 1.0 + 4.0 * stats["mean"]
    if family == "Morse":
        de = 0.40 + 1.10 * feats["G"]
        return Morse(De=de, re=2.0, a=0.5), {"De": round(de, 3), "a": 0.5}, 1.0 + 4.0 * stats["mean"]
    if family == "WoodsSaxon":
        v0 = 0.40 + 0.60 * feats["K"]
        return WoodsSaxon(V0=v0, R=5.0, a=0.6), {"V0": round(v0, 3), "R": 5.0, "a": 0.6}, 1.0 + 4.0 * stats["mean"]
    # Coulomb: v3.1 tried mass-from-colourfulness; it made E1 = 2*mass
    # dominate the fingerprint (flat, spread 0.15). v3.2 reverts to the
    # standard mass so Coulomb's dense spectrum is at least comparable.
    mass = 1.0 + 4.0 * stats["mean"]
    return Coulomb(Z=2.0), {"Z": 2.0}, mass


def solve_any(potential, mass=1.85, states=(0, 1, 2)):
    from pipeschrod import PipeSchrod
    from pipeschrod.steps import Grid, Solve
    pipe = PipeSchrod(m1=mass, m2=mass) >> potential >> Grid(N=200, rmax=20.0) >> Solve("FGH")
    res = pipe.result
    r = np.asarray(res.r, dtype=float)
    densities, energies = [], np.asarray(res.bound_energies, dtype=float)
    for s in states:
        if s < len(res.bound_psi):
            psi = np.asarray(res.bound_psi[s], dtype=float)
            d = psi ** 2; d /= d.max()
            densities.append(d)
        else:
            densities.append(densities[-1])
    return r, densities, energies


BASE = os.path.dirname(os.path.abspath(__file__))
WORKS = [
    ("mona-lisa", "Mona Lisa", "Leonardo da Vinci", "c. 1503-1506"),
    ("starry-night", "The Starry Night", "Vincent van Gogh", "1889"),
    ("great-wave", "The Great Wave off Kanagawa", "Katsushika Hokusai", "c. 1831"),
    ("pearl-earring", "Girl with a Pearl Earring", "Johannes Vermeer", "c. 1665"),
    ("water-lilies", "Water Lilies", "Claude Monet", "1919"),
    ("the-scream", "The Scream", "Edvard Munch", "1893"),
]

def style_b(img, r, dens):
    W, H = img.width, img.height
    arr = np.asarray(img).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.hypot(xx - W / 2, yy - H / 2) / np.hypot(W / 2, H / 2)
    fields = [np.interp(dist * r[-1], r, d) for d in dens]
    out = arr.copy()
    for ch in range(3):
        out[..., ch] = arr[..., ch] * (0.55 + 0.60 * fields[ch])
    shift = (fields[1] * 7).astype(int)
    Rb = np.zeros_like(out[..., 0]); Bb = np.zeros_like(out[..., 2])
    for y in range(H):
        s = int(shift[y, W // 2]); Rb[y] = np.roll(out[y, :, 0], s); Bb[y] = np.roll(out[y, :, 2], -s)
    out[..., 0] = 0.65 * out[..., 0] + 0.35 * Rb
    out[..., 2] = 0.65 * out[..., 2] + 0.35 * Bb
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def main():
    rows = []
    for i, (slug, title, artist, year) in enumerate(WORKS, 1):
        src = f"{BASE}/sources/{slug}.jpg"
        raw = open(src, "rb").read()
        stats = image_stats(src)
        family, scores, feats = select_family(stats)
        pot, params, mass = build_potential(family, stats, feats)
        r, dens, energies = solve_any(pot, mass=mass)
        img = Image.open(src).convert("RGB")
        W = 1000
        img = img.resize((W, int(img.height * W / img.width)), Image.LANCZOS)
        piece = style_b(img, r, dens)
        out = f"{BASE}/pieces/classics-{i:02d}-{slug}.png"
        piece.save(out)
        ranked = sorted(scores.items(), key=lambda kv: -kv[1])
        row = {"piece": i, "file": f"classics-{i:02d}-{slug}.png", "title": title, "artist": artist, "year": year,
               "family": family, "params": params, "mass": round(mass, 3),
               "bound_states": int(len(energies)), "E1_E5": [round(float(e), 4) for e in energies[:5]],
               "spread_E5_E1": round(float(energies[4] - energies[0]), 3) if len(energies) >= 5 else None,
               "runner_up": f"{ranked[1][0]} ({ranked[1][1]:.2f} vs {ranked[0][1]:.2f})",
               "sha256_16": hashlib.sha256(raw).hexdigest()[:16]}
        rows.append(row)
        print(f"#{i:02d} {title}: {family} {params} bound={row['bound_states']} spread={row['spread_E5_E1']} E1={row['E1_E5'][0]}")
    with open(f"{BASE}/traits.json", "w") as f: json.dump(rows, f, indent=2)
    with open(f"{BASE}/traits.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["piece", "file", "title", "artist", "year", "family", "params", "mass", "bound_states", "E1", "E2", "E3", "E4", "E5", "spread_E5_E1", "runner_up", "source_sha256_16"])
        for t in rows:
            e = t["E1_E5"] + [""] * (5 - len(t["E1_E5"]))
            w.writerow([t["piece"], t["file"], t["title"], t["artist"], t["year"], t["family"], json.dumps(t["params"]), t["mass"], t["bound_states"], *e, t["spread_E5_E1"], t["runner_up"], t["sha256_16"]])
    lines = ["# Classics, Solved — QRodinger Eigenphoto v3", "",
             "Six public-domain masterpieces, each solved as its own quantum system (family rule v3.2) and repainted by Style B RGB Superposition: R/G/B channels modulated by bound states 0/1/2 of the work's own spectrum.", "",
             "| # | Work | Artist | Family | Params | Bound | E1–E5 (GeV) | Spread |", "|---|---|---|---|---|---|---|---|"]
    for t in rows:
        lines.append(f"| {t['piece']:02d} | {t['title']} | {t['artist']}, {t['year']} | {t['family']} | {json.dumps(t['params'])} | {t['bound_states']} | {', '.join(str(x) for x in t['E1_E5'])} | {t['spread_E5_E1']} |")
    with open(f"{BASE}/traits.md", "w") as f: f.write("\n".join(lines) + "\n")
    # contact sheet: 2 cols x 3 rows of pieces with labels
    tw = 470; label_h = 30; pad = 12
    thumbs = []
    for t in rows:
        im = Image.open(f"{BASE}/pieces/{t['file']}")
        thumbs.append(im.resize((tw, int(tw * im.height / im.width)), Image.LANCZOS))
    rh = max(thumbs[0].height, thumbs[1].height)
    # rows have mixed aspect; use per-row heights
    row_h = []
    for r_ in range(3):
        row_h.append(max(thumbs[r_ * 2].height, thumbs[r_ * 2 + 1].height))
    sheet_h = sum(row_h) + 3 * label_h + 4 * pad
    sheet = Image.new("RGB", (tw * 2 + 3 * pad, sheet_h), "white")
    d = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    except OSError: font = ImageFont.load_default()
    y = pad
    for r_ in range(3):
        for c in range(2):
            t = rows[r_ * 2 + c]; x = pad + c * (tw + pad)
            sheet.paste(thumbs[r_ * 2 + c], (x, y))
            d.text((x + 4, y + row_h[r_] + 5), f"#{t['piece']:02d} {t['title']} — {t['family']}", fill=(0, 0, 0), font=font)
        y += row_h[r_] + label_h + pad
    sheet.save(f"{BASE}/contact-sheet.png")
    print("contact sheet done")

if __name__ == "__main__":
    main()
