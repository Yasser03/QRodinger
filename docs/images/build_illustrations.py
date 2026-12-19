#!/usr/bin/env python3
"""Build the README illustrations in the neon style of the original
ecosystem poster, from real renders of the engine (no stock art, no
generated lettering: every label is set here, so it is always correct).

    uv run python docs/images/build_illustrations.py

Writes ecosystem.png, luminous-collection.png, how-it-works.png and
quantum-qr.png next to this script. Takes about a minute.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PEARL = str(ROOT / "website/sources/vermeer-girl-with-a-pearl-earring.jpg")

CYAN, PINK, VIOLET, GREEN = (40, 220, 255), (255, 70, 190), (160, 110, 255), (90, 255, 150)
GOLD, ORANGE, WHITE, MUTED = (255, 205, 70), (255, 130, 40), (240, 240, 250), (170, 175, 200)


def font(px, bold=True):
    for n in (["DejaVuSans-Bold.ttf"] if bold else ["DejaVuSans.ttf"]):
        try:
            return ImageFont.truetype(n, px)
        except OSError:
            pass
    return ImageFont.load_default()


class Poster:
    """A dark canvas with additive neon layers (glow = blurred copy)."""

    def __init__(self, w, h, ripples=True, seed=3):
        self.w, self.h = w, h
        yy, xx = np.mgrid[0:h, 0:w]
        g = np.zeros((h, w, 3), np.float32)
        g[..., 0], g[..., 1], g[..., 2] = 6, 7, 16
        g += (np.exp(-(((xx - w / 2) / (0.6 * w)) ** 2 + ((yy - h / 2) / (0.7 * h)) ** 2))
              [..., None] * np.array([14, 10, 34], np.float32))
        if ripples:  # concentric wave rings, like a probability ripple
            r = np.hypot(xx - w / 2, (yy - h * 0.55) * 1.6)
            ring = (0.5 + 0.5 * np.cos(r / 9.0)) ** 8 * np.exp(-r / (0.45 * w))
            g += ring[..., None] * np.array([70, 40, 150], np.float32)
        rng = np.random.default_rng(seed)
        for _ in range(int(w * h / 2500)):  # faint stars
            x, y = rng.integers(0, w), rng.integers(0, h)
            g[y, x] += rng.uniform(40, 120)
        self.base = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
        self.neon = Image.new("RGB", (w, h))
        self.nd = ImageDraw.Draw(self.neon)
        self.top = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.td = ImageDraw.Draw(self.top)

    # neon strokes (glow) --------------------------------------------------
    def box(self, xy, col, width=4, radius=18):
        self.nd.rounded_rectangle(xy, radius=radius, outline=col, width=width)

    def line(self, pts, col, width=4):
        self.nd.line(pts, fill=col, width=width, joint="curve")

    def arrow(self, a, b, col, width=5, head=20):
        self.line([a, b], col, width)
        ang = np.arctan2(b[1] - a[1], b[0] - a[0])
        for s in (-1, 1):
            p = (b[0] - head * np.cos(ang + s * 0.45), b[1] - head * np.sin(ang + s * 0.45))
            self.line([b, p], col, width)

    def curve(self, a, b, col, bend=0.25, width=4):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        cx, cy = mx - (b[1] - a[1]) * bend, my + (b[0] - a[0]) * bend
        t = np.linspace(0, 1, 60)[:, None]
        pts = (1 - t) ** 2 * np.array(a) + 2 * (1 - t) * t * np.array([cx, cy]) + t**2 * np.array(b)
        self.line([tuple(p) for p in pts], col, width)

    def glow_text(self, xy, text, px, col, anchor="la", bold=True):
        f = font(px, bold)
        self.nd.text(xy, text, font=f, fill=col, anchor=anchor)
        self.td.text(xy, text, font=f, fill=tuple(min(255, c + 60) for c in col) + (255,),
                     anchor=anchor)

    def text(self, xy, text, px, col=WHITE, anchor="la", bold=False):
        self.td.text(xy, text, font=font(px, bold), fill=col + (255,), anchor=anchor)

    def pill(self, center, text, px, col):
        f = font(px)
        tw = self.td.textlength(text, font=f)
        x, y = center
        box = (x - tw / 2 - px * 0.7, y - px * 0.85, x + tw / 2 + px * 0.7, y + px * 0.85)
        self.td.rounded_rectangle(box, radius=int(px * 0.6), fill=(10, 10, 24, 230))
        self.box(box, col, width=3, radius=int(px * 0.6))
        self.glow_text((x, y), text, px, col, anchor="mm")

    def image(self, img, xy, size, col=None, radius=14):
        im = img.convert("RGB").resize(size, Image.LANCZOS)
        mask = Image.new("L", size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
        self.top.paste(im, xy, mask)
        if col:
            self.box((xy[0] - 4, xy[1] - 4, xy[0] + size[0] + 3, xy[1] + size[1] + 3), col, 3,
                     radius + 3)

    def render(self):
        glow = self.neon.filter(ImageFilter.GaussianBlur(10))
        glow2 = self.neon.filter(ImageFilter.GaussianBlur(28))
        a = (np.asarray(self.base, np.float32) + 1.0 * np.asarray(self.neon, np.float32)
             + 1.4 * np.asarray(glow, np.float32) + 1.1 * np.asarray(glow2, np.float32))
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        out.alpha_composite(self.top)
        return out.convert("RGB")


def art():
    """Real renders used across the posters (unwatermarked, modest size)."""
    from qrodinger.art.luminous import render

    spec = {
        "wavefront": ("Anna", PEARL, "neon"), "mandala": ("Baby Leo, 3 March", None, None),
        "trails": ("Baby Leo, 3 March", None, None), "silk": ("Sofia", PEARL, None),
        "resonance": ("Acme Labs", None, None),
        "quasicrystal": ("Baby Leo, 3 March", None, None),
        "orbital": ("Dr Amira Haddad", None, None),
        "ribbons": ("Jane & Omar, 12 June 2027", None, None),
    }
    out = {}
    for style, (seed, photo, pal) in spec.items():
        out[style], _ = render(style, seed, size=640, palette=pal, photo=photo)
        print("rendered", style)
    frames = []
    _, p = render("mandala", "Baby Leo, 3 March", size=300)
    for k in range(3):
        frames.append(render("mandala", "Baby Leo, 3 March", size=300,
                             t=p["t"] + k * 0.7, ref=p["exposure_ref"])[0])
    out["frames"] = frames
    return out


def cornell_plot(w, h, col):
    """A small neon plot of V(r) = -4a/3r + br and |psi_2|^2 (real solve)."""
    import qrodinger as q

    alpha, b, mass = q.hash_to_potential("BEGIN:VCARD")
    r, dens, _ = q.solve_schrodinger(alpha, b, mass, state=2)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    rr = np.linspace(0.6, 12, 200)
    V = -4 * alpha / (3 * rr) + b * rr
    vx = 20 + (rr - rr.min()) / np.ptp(rr) * (w - 40)
    vy = h - 20 - (V - V.min()) / np.ptp(V) * (h - 40)
    d.line(list(zip(vx, vy)), fill=col, width=4)
    keep = r <= 12
    dx = 20 + r[keep] / 12 * (w - 40)
    dy = h - 20 - dens[keep] * (h - 40) * 0.8
    d.line(list(zip(dx, dy)), fill=GREEN, width=4)
    return img


def card(P, box, col, title, captions=()):
    """A framed zone: neon border, title pill on the top edge, captions at
    the bottom inside."""
    x0, y0, x1, y1 = box
    P.td.rounded_rectangle(box, radius=20, fill=(8, 8, 20, 170))
    P.box(box, col, 3, 20)
    P.pill(((x0 + x1) / 2, y0), title, 28, col)
    for k, line in enumerate(reversed(captions)):
        P.text(((x0 + x1) / 2, y1 - 26 - k * 30), line, 23, MUTED, "mm")


def ecosystem(A):
    W, H = 2112, 1168
    P = Poster(W, H)
    P.box((560, 22, 1552, 118), CYAN, 5, 24)
    P.glow_text((W / 2, 70), "QRÖDINGER ECOSYSTEM", 56, CYAN, anchor="mm")
    hub, R = (W / 2, 615), 175
    cards = {
        "input": ((60, 175, 560, 445), CYAN, "1 · Input", ["photo · names · date · vCard"]),
        "system": ((780, 175, 1332, 405), PINK, "2 · Quantum system",
                   ["potential V and its quantum numbers"]),
        "solve": ((1552, 175, 2052, 445), VIOLET, "3 · Solve",
                  ["PipeSchrod · PipeSchrod-TD"]),
        "art": ((1552, 490, 2052, 870), GREEN, "4 · Luminous art", ["eight styles"]),
        "motion": ((1552, 915, 2052, 1140), ORANGE, "5 · Motion",
                   ["loops · reveals · reels"]),
        "verify": ((780, 880, 1332, 1140), GOLD, "6 · Verify & Registry",
                   ["OpenCV decode · 35 records"]),
        "qr": ((60, 790, 560, 1140), PINK, "7 · Quantum QR", ["|ψ|² sizes every module"]),
        "vault": ((60, 490, 560, 745), CYAN, "8 · Vault", ["AES-256-GCM · photo-bound key"]),
    }
    for box, col, *_ in cards.values():  # connectors: hub edge -> card edge
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        tx = min(max(hub[0], x0), x1) if x0 > hub[0] or x1 < hub[0] else cx
        ty = y1 if y1 < hub[1] - R else (y0 if y0 > hub[1] + R else cy)
        if x1 < hub[0] - R:
            tx = x1
        elif x0 > hub[0] + R:
            tx = x0
        ang = np.arctan2(ty - hub[1], tx - hub[0])
        start = (hub[0] + R * np.cos(ang), hub[1] + R * np.sin(ang))
        P.curve(start, (tx, ty), col, bend=0.08, width=4)
    for box, col, title, caps in cards.values():
        card(P, box, col, title, caps)
    P.image(A["mandala"], (int(hub[0] - R), int(hub[1] - R)), (2 * R, 2 * R), VIOLET, R)
    cap = "Schrödinger's equation, rendered as light"
    tw = P.td.textlength(cap, font=font(25))
    P.td.rounded_rectangle((hub[0] - tw / 2 - 16, hub[1] + R + 16, hub[0] + tw / 2 + 16,
                            hub[1] + R + 58), radius=18, fill=(8, 8, 20, 235))
    P.text((hub[0], hub[1] + R + 37), cap, 25, WHITE, "mm", True)
    # contents
    P.image(Image.open(PEARL), (95, 225), (125, 150), CYAN, 10)
    P.text((250, 245), "“Jane & Omar,", 27, WHITE)
    P.text((250, 282), "  12 June 2027”", 27, WHITE)
    P.text((250, 335), "BEGIN:VCARD", 23, MUTED)
    P.text((250, 365), "FN:Jane Doe …", 23, MUTED)
    P.image(cornell_plot(440, 150, PINK), (836, 205), (440, 150), PINK, 10)
    P.text((1802, 270), "iħ ∂ψ/∂t = Ĥψ", 42, WHITE, "mm", True)
    P.text((1802, 330), "Hψ = Eψ", 32, MUTED, "mm", True)
    P.text((1802, 375), "FGH · split-step FFT", 23, MUTED, "mm")
    for i, sname in enumerate(["wavefront", "trails", "quasicrystal", "ribbons"]):
        P.image(A[sname], (1645 + (i % 2) * 165, 522 + (i // 2) * 150), (150, 140), GREEN, 10)
    for i, f in enumerate(A["frames"]):
        P.image(f, (1600 + i * 140, 955), (125, 125), ORANGE, 8)
    P.text((1056, 950), "E1 3.7944 · E2 4.5636", 30, GOLD, "mm", True)
    P.text((1056, 995), "E3 5.0491 · E4 5.4462", 30, GOLD, "mm", True)
    P.text((1056, 1045), "✓ verified · ✓ registered", 27, GREEN, "mm", True)
    qr = Image.open(ROOT / "pilot/pieces/qrodinger-006.png")
    P.image(qr, (110, 835), (210, 210), PINK, 8)
    P.text((350, 880), "standard", 24, WHITE)
    P.text((350, 912), "payload,", 24, WHITE)
    P.text((350, 944), "decoded", 24, WHITE)
    P.text((350, 976), "before it", 24, WHITE)
    P.text((350, 1008), "is saved", 24, WHITE)
    P.text((310, 560), "artwork", 27, WHITE, "mm", True)
    P.text((310, 600), "↕", 27, MUTED, "mm", True)
    P.text((310, 640), "fingerprint ↔ sealed photo", 27, WHITE, "mm", True)
    P.render().save(HERE / "ecosystem.png", optimize=True)


def collection(A):
    W, H = 2000, 1240
    P = Poster(W, H, ripples=False)
    P.box((500, 24, 1500, 120), PINK, 5, 24)
    P.glow_text((W / 2, 72), "THE LUMINOUS COLLECTION", 50, PINK, anchor="mm")
    names = [("wavefront", "Wavefront Portrait", CYAN), ("mandala", "Quantum Mandala", PINK),
             ("trails", "Light Trails", ORANGE), ("silk", "Silk Current", VIOLET),
             ("resonance", "Resonance", CYAN), ("quasicrystal", "Quasicrystal", PINK),
             ("orbital", "Orbital Nebula", VIOLET), ("ribbons", "Wave Ribbons", GREEN)]
    s, gap = 420, 56
    x0 = (W - (4 * s + 3 * gap)) // 2
    for i, (key, label, col) in enumerate(names):
        x, y = x0 + (i % 4) * (s + gap), 170 + (i // 4) * (s + 100)
        P.image(A[key], (x, y), (s, s), col, 16)
        P.glow_text((x + s / 2, y + s + 40), label, 32, col, anchor="mm")
    P.render().save(HERE / "luminous-collection.png", optimize=True)


def how_it_works(A):
    W, H = 2000, 700
    P = Poster(W, H, ripples=False)
    P.glow_text((W / 2, 70), "HOW A PIECE IS MADE", 52, CYAN, anchor="mm")
    steps = [("Your input", CYAN, Image.open(PEARL), ["photo, names,", "date or vCard"]),
             ("Quantum system", PINK, cornell_plot(300, 300, PINK), ["a potential and", "quantum numbers"]),
             ("Solve", VIOLET, None, ["Schrödinger's", "equation"]),
             ("Render as light", GREEN, A["wavefront"], ["additive HDR,", "bloom, palette"]),
             ("Verify & register", GOLD, None, ["parameters, hashes,", "fingerprint"])]
    s, gap = 290, 95
    x0 = (W - (5 * s + 4 * gap)) // 2
    for i, (title, col, img, sub) in enumerate(steps):
        x, y = x0 + i * (s + gap), 170
        if img is not None:
            P.image(img, (x, y), (s, s), col, 16)
        else:
            P.box((x - 4, y - 4, x + s + 3, y + s + 3), col, 3, 19)
            if title == "Solve":
                P.text((x + s / 2, y + s / 2 - 30), "iħ ∂ψ/∂t = Ĥψ", 34, WHITE, "mm", True)
                P.text((x + s / 2, y + s / 2 + 30), "Hψ = Eψ", 30, MUTED, "mm", True)
            else:
                P.text((x + s / 2, y + s / 2 - 50), "E1 3.7944", 28, GOLD, "mm", True)
                P.text((x + s / 2, y + s / 2 - 10), "E2 4.5636", 28, GOLD, "mm", True)
                P.text((x + s / 2, y + s / 2 + 30), "E3 5.0491", 28, GOLD, "mm", True)
                P.text((x + s / 2, y + s / 2 + 75), "✓ registered", 28, GREEN, "mm", True)
        P.glow_text((x + s / 2, y + s + 50), title, 32, col, anchor="mm")
        for k, line in enumerate(sub):
            P.text((x + s / 2, y + s + 95 + k * 32), line, 24, MUTED, "mm")
        if i < len(steps) - 1:
            P.arrow((x + s + 14, y + s / 2), (x + s + gap - 14, y + s / 2), col, 5, 18)
    P.render().save(HERE / "how-it-works.png", optimize=True)


def quantum_qr():
    import qrodinger as q

    W, H = 2000, 760
    P = Poster(W, H, ripples=False)
    P.glow_text((W / 2, 64), "QUANTUM QR: A CODE PAINTED BY ITS OWN WAVEFUNCTION", 44, PINK,
                anchor="mm")
    card = q.build_vcard(name="Jane Doe", title="Researcher", email="jane@example.edu")
    P.box((90, 170, 560, 560), CYAN, 3, 18)
    for k, line in enumerate(card.split("\r\n")[:8]):
        line = line if len(line) <= 26 else line[:25] + "…"
        P.text((115, 200 + k * 42), line, 25, WHITE if k > 1 else MUTED)
    P.glow_text((325, 610), "vCard → SHA-256", 30, CYAN, anchor="mm")
    P.arrow((585, 365), (690, 365), CYAN, 5, 18)
    P.image(cornell_plot(420, 390, PINK), (715, 170), (420, 390), PINK, 14)
    P.glow_text((925, 610), "Cornell system → |ψ₂(r)|²", 30, PINK, anchor="mm")
    P.arrow((1160, 365), (1265, 365), PINK, 5, 18)
    a, b, m = q.hash_to_potential(card)
    r, dens, _ = q.solve_schrodinger(a, b, m, state=2)
    matrix, _ = q.build_matrix(card)
    code = q.render_qr(matrix, r, dens, 1.0, cell=16, colour=(30, 40, 110))
    P.image(code, (1290, 150), (430, 430), GREEN, 10)
    P.glow_text((1505, 610), "modules sized by |ψ|², decoded ✓", 30, GREEN, anchor="mm")
    P.text((W / 2, 690), "Real QR codes: standard payload, level-H error correction, every "
           "render decoded before it is saved.", 26, MUTED, "mm")
    P.render().save(HERE / "quantum-qr.png", optimize=True)


def main():
    A = art()
    ecosystem(A)
    collection(A)
    how_it_works(A)
    quantum_qr()
    for n in ("ecosystem", "luminous-collection", "how-it-works", "quantum-qr"):
        p = HERE / f"{n}.png"
        print(p.name, Image.open(p).size, p.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
