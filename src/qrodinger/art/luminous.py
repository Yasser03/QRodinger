"""Luminous: quantum states rendered as light.

Seven styles, each a *display* of a genuine solution of Schrödinger's
equation. The physics generates the geometry; the renderer accumulates it
as additive light (HDR buffer, bloom, filmic tone-map), the way long
exposures of light trails are made. Every piece is deterministic in its
seed (a name, a message, or a photo's bytes), and the parameters that
define it are returned so they can be recorded in traits and the registry.

Styles (``STYLES``):

- ``mandala``   superposed 2D harmonic-oscillator eigenstates (Laguerre-Gauss
                modes) whose angular momenta share a factor k: exact k-fold
                symmetry. Drawn as iso-density and phase lines.
- ``trails``    de Broglie-Bohm trajectories: integral curves of the
                probability current j/rho while wavepackets collide
                (split-operator TDSE). Optional photo terrain.
- ``silk``      the Scattering Art current field over a photo, drawn as
                tens of thousands of translucent glowing streamlines.
- ``resonance`` degenerate eigenmodes of a square quantum billiard
                (n^2 + m^2 = E): Chladni-like nodal lace.
- ``quasicrystal`` a free-particle eigenstate made of n plane waves of equal
                energy in an n-fold star: quasiperiodic lace with vortices.
- ``orbital``   a superposition of hydrogen eigenstates, |psi|^2 sampled as
                a cloud of stars, coloured by phase.
- ``ribbons``   a wavepacket in a 1D potential, Re psi and Im psi drawn
                through time in perspective as silk ribbons.
- ``wavefront`` a portrait: a matter wave propagated through the photo
                (paraxial Schrödinger equation); its wavefronts flow around
                the face and glow with the photo's brightness.

What may be claimed: classical computer simulations or exact analytic
solutions of Schrödinger's equation, displayed as light. Colours are
display choices. No quantum hardware.
"""

import hashlib

import cv2
import numpy as np
from PIL import Image

# --------------------------------------------------------------------------
# Seeds and palettes
# --------------------------------------------------------------------------


def seed_bytes(seed):
    """Accept str, bytes, or a path-like photo already read as bytes."""
    if isinstance(seed, str):
        return seed.encode("utf-8")
    return bytes(seed)


def rng_for(seed, style):
    digest = hashlib.sha256(style.encode() + b"\0" + seed_bytes(seed)).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "big")), digest.hex()[:12]


def _hex(h):
    return tuple(int(h[i : i + 2], 16) / 255 for i in (1, 3, 5))


PALETTES = {
    "solstice": ["#00c8ff", "#2f6bff", "#9a3dff", "#ff3d9a", "#ff9d1a", "#ffe08a"],
    "aurora": ["#1236ff", "#00d5ff", "#5dffb4", "#fff04d", "#ff8a1a", "#ff2d6f"],
    "ember": ["#7a0bff", "#ff1f5a", "#ff6a00", "#ffb000", "#fff1b0"],
    "glacier": ["#1a1aff", "#0090ff", "#00e1ff", "#9ff9ff", "#ffffff"],
    "nebula": ["#3b1cff", "#a12bff", "#ff2fb4", "#ff7a59", "#ffd166"],
    "jade": ["#003cff", "#00a6ff", "#00e0b0", "#c6ff4d", "#fff7c2"],
    "rose gold": ["#5a1aff", "#d63cff", "#ff6f91", "#ffb38a", "#fff0d6"],
    "neon": ["#ff2fd0", "#ff3355", "#ffb000", "#ffe14d", "#26e0ff", "#3d5bff"],
}


class Palette:
    """A smooth gradient through colour stops; t wraps around [0, 1)."""

    def __init__(self, stops, name="custom"):
        self.name = name
        rgb = np.array([_hex(s) if isinstance(s, str) else s for s in stops], float)
        self.rgb = np.vstack([rgb, rgb[:1]])  # cyclic
        self.x = np.linspace(0, 1, len(self.rgb))

    def __call__(self, t):
        t = np.mod(np.asarray(t, float), 1.0)
        return np.stack([np.interp(t, self.x, self.rgb[:, c]) for c in range(3)], -1)


def palette_from_photo(path, n=6):
    """The photo's own colours, saturated: hue-sorted dominant tones."""
    img = Image.open(path).convert("RGB").resize((96, 96))
    hsv = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2HSV_FULL).reshape(-1, 3) / 255.0
    keep = hsv[(hsv[:, 1] > 0.25) & (hsv[:, 2] > 0.25)]
    if len(keep) < n * 4:  # near-greyscale photo: fall back to a named palette
        return Palette(PALETTES["solstice"], "solstice")
    hues = np.sort(keep[:, 0])
    picks = hues[np.linspace(0, len(hues) - 1, n).astype(int)]
    stops = []
    for h in picks:
        c = cv2.cvtColor(np.uint8([[[int(h * 255), 230, 255]]]), cv2.COLOR_HSV2RGB_FULL)
        stops.append(tuple(c[0, 0] / 255.0))
    return Palette(stops, "photo")


# Curated colourways per style; without an explicit choice the seed picks one,
# so two clients with the same style still get different colours.
STYLE_PALETTES = {
    "mandala": ["solstice", "aurora", "nebula", "jade"],
    "trails": ["solstice", "ember", "aurora", "nebula"],
    "silk": ["solstice", "nebula", "jade", "ember"],
    "resonance": ["glacier", "jade", "rose gold", "solstice"],
    "quasicrystal": ["rose gold", "solstice", "aurora", "glacier"],
    "orbital": ["nebula", "solstice", "ember", "glacier"],
    "ribbons": ["aurora", "solstice", "rose gold", "jade"],
    "wavefront": ["neon", "solstice", "aurora", "rose gold"],
}


def get_palette(palette, photo=None, style=None, rng=None):
    names = STYLE_PALETTES.get(style, ["solstice"])
    # always consume the draw, so choosing a palette never changes geometry
    pick = names[int(rng.integers(len(names)))] if rng is not None else names[0]
    if palette is None:
        palette = pick
    if isinstance(palette, Palette):
        return palette
    if palette == "photo":
        if photo is None:
            raise ValueError("palette='photo' needs a photo")
        return palette_from_photo(photo)
    return Palette(PALETTES[palette], palette)


# --------------------------------------------------------------------------
# The light canvas: additive splatting, bloom, tone-map
# --------------------------------------------------------------------------


class Light:
    """An HDR canvas. Lines and points add light; ``image`` develops it."""

    STEP = 0.6  # px between splats along a line

    def __init__(self, size):
        self.S = int(size)
        self.buf = np.zeros((3, self.S * self.S))

    def points(self, xy, rgb, w):
        """Bilinear splat of points (px coords) with colours and weights."""
        S = self.S
        x, y = xy[:, 0] - 0.5, xy[:, 1] - 0.5
        ok = (x >= 0) & (y >= 0) & (x < S - 1) & (y < S - 1)
        x, y, rgb, w = x[ok], y[ok], rgb[ok], w[ok]
        x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
        fx, fy = x - x0, y - y0
        for dx, dy, ww in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)),
                           (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            idx = (y0 + dy) * S + (x0 + dx)
            for c in range(3):
                self.buf[c] += np.bincount(idx, weights=rgb[:, c] * w * ww,
                                           minlength=S * S)

    def polylines(self, pts, rgb, w, valid):
        """Draw segments pts[i] -> pts[i+1] where ``valid[i]``; light per
        unit length is constant, so density of samples does not matter."""
        p0, p1 = pts[:-1][valid], pts[1:][valid]
        c = 0.5 * (rgb[:-1] + rgb[1:])[valid]
        ww = 0.5 * (w[:-1] + w[1:])[valid]
        seg = p1 - p0
        length = np.hypot(seg[:, 0], seg[:, 1])
        keep = (length > 1e-9) & (length < self.S * 0.25)  # drop wrap jumps
        p0, seg, c, ww, length = p0[keep], seg[keep], c[keep], ww[keep], length[keep]
        n = np.maximum(1, np.ceil(length / self.STEP)).astype(np.int64)
        idx = np.repeat(np.arange(len(n)), n)
        start = np.repeat(np.cumsum(n) - n, n)
        f = (np.arange(n.sum()) - start + 0.5) / n[idx]
        xy = p0[idx] + seg[idx] * f[:, None]
        self.points(xy, c[idx], ww[idx] * length[idx] / n[idx])

    def paths(self, paths, colours, weights=None):
        """A list of (n, 2) px arrays; colours per path (3,) or per vertex."""
        if not paths:
            return
        pts = np.vstack(paths)
        rgb = np.vstack([np.broadcast_to(np.asarray(c, float), (len(p), 3))
                         for p, c in zip(paths, colours)])
        if weights is None:
            w = np.ones(len(pts))
        else:
            w = np.concatenate([np.broadcast_to(np.asarray(v, float), (len(p),))
                                for p, v in zip(paths, weights)])
        ends = np.cumsum([len(p) for p in paths])[:-1] - 1
        valid = np.ones(len(pts) - 1, bool)
        valid[ends] = False
        self.polylines(pts, rgb, w, valid)

    def field(self, rgb_image, gain=1.0):
        """Add a whole (S, S, 3) light image (e.g. a density glow)."""
        img = cv2.resize(np.asarray(rgb_image, np.float32), (self.S, self.S),
                         interpolation=cv2.INTER_CUBIC)
        self.buf += gain * np.clip(img, 0, None).reshape(-1, 3).T

    def image(self, exposure=2.4, bloom=1.0, gamma=1.0, bg=None, ref=None):
        """Develop the light. ``ref`` fixes the exposure reference (videos
        pass the final frame's, so brightness does not pump); the value
        used is kept in ``self.ref``."""
        S = self.S
        img = self.buf.T.reshape(S, S, 3).astype(np.float32)
        hdr = img.copy()
        for sigma, k in ((0.0025, 0.9), (0.009, 0.55), (0.03, 0.35)):
            hdr += bloom * k * cv2.GaussianBlur(img, (0, 0), max(0.6, S * sigma))
        lum = hdr.mean(axis=2)
        if ref is None:
            ref = float(np.percentile(lum[lum > 0], 99.6)) if (lum > 0).any() else 1.0
        self.ref = ref
        out = 1.0 - np.exp(-exposure * hdr / max(ref, 1e-12))
        if bg is not None:  # faint coloured night behind the light
            yy, xx = np.mgrid[0:S, 0:S] / S - 0.5
            vign = np.exp(-4.0 * (xx**2 + yy**2))[..., None]
            out = out + (1 - out) * np.asarray(bg, np.float32) * 0.06 * vign
        out = np.clip(out, 0, 1) ** (1.0 / gamma)
        return Image.fromarray((out * 255 + 0.5).astype(np.uint8))


_CACHE = {}  # expensive simulations, reused across video frames


def _cached(key, compute, keep=4):
    if key not in _CACHE:
        if len(_CACHE) >= keep:
            _CACHE.pop(next(iter(_CACHE)))
        _CACHE[key] = compute()
    return _CACHE[key]


def _contours(Z, level):
    from contourpy import contour_generator

    return [line for line in contour_generator(z=Z).lines(level) if len(line) > 2]


def _bilinear(F, x, y):
    """Sample F[y, x] at float coords (vectorised, clamped)."""
    n0, n1 = F.shape
    x = np.clip(x, 0, n1 - 1.001)
    y = np.clip(y, 0, n0 - 1.001)
    i, j = y.astype(np.int64), x.astype(np.int64)
    fx, fy = x - j, y - i
    return ((F[i, j] * (1 - fx) + F[i, j + 1] * fx) * (1 - fy)
            + (F[i + 1, j] * (1 - fx) + F[i + 1, j + 1] * fx) * fy)


# --------------------------------------------------------------------------
# Special functions (stable recurrences)
# --------------------------------------------------------------------------


def laguerre(p, a, x):
    """Generalised Laguerre polynomial L_p^a(x)."""
    prev, cur = np.zeros_like(x), np.ones_like(x)
    for k in range(p):
        prev, cur = cur, ((2 * k + 1 + a - x) * cur - (k + a) * prev) / (k + 1)
    return cur


def assoc_legendre(l, m, x):
    """Associated Legendre P_l^m(x), m >= 0 (Condon-Shortley phase)."""
    pmm = np.ones_like(x)
    if m > 0:
        somx2 = np.sqrt(np.clip(1 - x * x, 0, None))
        fact = 1.0
        for _ in range(m):
            pmm = -pmm * fact * somx2
            fact += 2.0
    if l == m:
        return pmm
    pmmp1 = x * (2 * m + 1) * pmm
    if l == m + 1:
        return pmmp1
    for ll in range(m + 2, l + 1):
        pmm, pmmp1 = pmmp1, ((2 * ll - 1) * x * pmmp1 - (ll + m - 1) * pmm) / (ll - m)
    return pmmp1


# --------------------------------------------------------------------------
# 1. Quantum Mandala
# --------------------------------------------------------------------------


def mandala(seed, size=2000, palette=None, photo=None, t=None, ref=None):
    """``t`` overrides the seeded moment: energies are integers, so the
    evolution is periodic in t with period 2 pi (a perfect video loop)."""
    rng, tag = rng_for(seed, "mandala")
    pal = get_palette(palette, photo, "mandala", rng)
    k = int(rng.integers(5, 13))
    nmodes = int(rng.integers(3, 5))
    steps = rng.choice([-2, -1, 1, 2, 0], size=nmodes, replace=True)
    steps[0] = rng.choice([-1, 1])  # at least one rotating mode
    modes = list(dict.fromkeys((int(rng.integers(0, 4)), int(k * s)) for s in steps))
    nmodes = len(modes)
    coef = rng.uniform(0.55, 1.0, nmodes) * np.exp(2j * np.pi * rng.random(nmodes))
    t_seed = float(rng.uniform(0, 2 * np.pi))
    t = t_seed if t is None else float(t)
    emax = max(2 * p + abs(m) + 1 for p, m in modes)
    ext = np.sqrt(2 * emax) + 2.2
    G = 900
    u = np.linspace(-ext, ext, G)
    X, Y = np.meshgrid(u, u)
    R, PH = np.hypot(X, Y), np.arctan2(Y, X)
    psi = np.zeros_like(X, complex)
    for (p, m), c in zip(modes, coef):
        mode = R ** abs(m) * laguerre(p, abs(m), R**2) * np.exp(-(R**2) / 2)
        mode = mode * np.exp(1j * m * PH)
        mode /= np.sqrt((np.abs(mode) ** 2).sum())
        psi += c * mode * np.exp(-1j * (2 * p + abs(m) + 1) * t)
    A = np.abs(psi)
    amax = A.max()
    L = Light(size)
    to_px = size / G
    off = float(rng.random())
    paths, cols, wts = [], [], []
    levels = amax * np.linspace(0.16, 0.94, 13) ** 1.2
    for i, lev in enumerate(levels):
        for line in _contours(A, lev):
            paths.append(line * to_px)
            cols.append(pal(off + 0.7 * i / len(levels)))
            wts.append(0.8)
    for j, theta in enumerate(np.linspace(0, np.pi, 7)[:-1]):
        F = np.real(psi * np.exp(-1j * theta))
        for line in _contours(F, 0.0):
            a = _bilinear(A, line[:, 0], line[:, 1]) / amax
            keep = a > 0.08
            if keep.sum() < 3:
                continue
            paths.append(line * to_px)
            cols.append(pal(off + 0.45 + 0.08 * j))
            wts.append(0.9 * np.clip(a, 0, 1) ** 0.9)
    L.paths(paths, cols, wts)
    glow = (A / amax) ** 2
    L.field(glow[..., None] * pal(off + 0.2) * 0.012)
    params = {"style": "mandala", "seed_tag": tag, "symmetry": k,
              "modes_p_m": modes, "t": round(t, 4), "palette": pal.name}
    img = L.image(exposure=2.6, bg=pal(off), ref=ref)
    params["exposure_ref"] = L.ref
    return img, params


# --------------------------------------------------------------------------
# 2. Light Trails (de Broglie-Bohm trajectories)
# --------------------------------------------------------------------------


def _tdse_kinetic(N, dt):
    k = 2 * np.pi * np.fft.fftfreq(N)
    KX, KY = np.meshgrid(k, k)
    return KX, KY, np.exp(-0.5j * (KX**2 + KY**2) * dt)


def _trails_sim(rng, photo, particles):
    N, dt = 400, 0.3
    x = np.arange(N)
    X, Y = np.meshgrid(x, x)
    npk = int(rng.choice([2, 2, 3]))
    ang0 = float(rng.uniform(0, 2 * np.pi))
    k0 = float(rng.uniform(0.6, 0.95))
    sigma = float(rng.uniform(8, 12))
    rad = 0.2 * N
    packets = []
    for i in range(npk):
        a = ang0 + 2 * np.pi * i / npk + rng.normal(0, 0.08)
        cx, cy = N / 2 + rad * np.cos(a), N / 2 + rad * np.sin(a)
        aim = a + np.pi + rng.normal(0, 0.18)  # near the centre, off-axis
        packets.append((cx, cy, k0 * np.cos(aim), k0 * np.sin(aim)))
    psi = np.zeros((N, N), complex)
    for cx, cy, kx, ky in packets:
        psi += np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * sigma**2)
                      + 1j * (kx * X + ky * Y))
    psi /= np.sqrt((np.abs(psi) ** 2).sum())
    # A seeded attractive well at the centre lenses the packets: the
    # trajectories swing round it, interfere and fan out.
    depth = float(rng.uniform(0.5, 1.3)) * k0**2
    wr = float(rng.uniform(0.04, 0.08)) * N
    V = -depth * np.exp(-((X - N / 2) ** 2 + (Y - N / 2) ** 2) / (2 * wr * wr))
    if photo is not None:
        img = Image.open(photo).convert("L").resize((N, N), Image.LANCZOS)
        V = V + 0.35 * k0**2 * np.asarray(img, float) / 255.0
    KX, KY, expT = _tdse_kinetic(N, dt)
    expV = np.exp(-0.5j * V * dt)
    edge = np.minimum(np.minimum(X, N - 1 - X), np.minimum(Y, N - 1 - Y)) / 18.0
    absorb = np.clip(edge, 0, 1) ** 0.3
    # particles sampled from |psi0|^2, labelled by packet and transverse offset
    p0 = np.abs(psi.ravel()) ** 2
    pick = rng.choice(N * N, size=particles, p=p0 / p0.sum())
    py, px = np.divmod(pick, N)
    px = px + rng.uniform(-0.5, 0.5, particles)
    py = py + rng.uniform(-0.5, 0.5, particles)
    label = np.zeros(particles)
    for i, (cx, cy, kx, ky) in enumerate(packets):
        d = np.hypot(px - cx, py - cy)
        mine = d < 3.5 * sigma
        kk = np.hypot(kx, ky)
        transverse = ((px - cx) * (-ky) + (py - cy) * kx) / kk / (2.5 * sigma)
        label[mine] = i / npk + 0.5 / npk * np.clip(transverse[mine], -1, 1)
    steps = int(2.6 * rad / k0 / dt)
    rec = 2
    traj = np.full((particles, steps // rec + 1, 2), np.nan)
    alive = np.ones(particles, bool)
    traj[:, 0, 0], traj[:, 0, 1] = px, py
    vcap = 3.0 * k0
    for s in range(1, steps + 1):
        psi *= expV
        psi = np.fft.ifft2(expT * np.fft.fft2(psi))
        psi *= expV * absorb
        fk = np.fft.fft2(psi)
        gx, gy = np.fft.ifft2(1j * KX * fk), np.fft.ifft2(1j * KY * fk)
        rho = np.abs(psi) ** 2
        eps = 1e-7 * rho.max()
        vx = np.imag(np.conj(psi) * gx) / (rho + eps)
        vy = np.imag(np.conj(psi) * gy) / (rho + eps)
        ux, uy = _bilinear(vx, px, py), _bilinear(vy, px, py)
        sp = np.hypot(ux, uy)
        scale = np.minimum(1.0, vcap / (sp + 1e-12))
        px = px + ux * scale * dt
        py = py + uy * scale * dt
        alive &= (px > 2) & (py > 2) & (px < N - 3) & (py < N - 3)
        if s % rec == 0:
            traj[alive, s // rec, 0] = px[alive]
            traj[alive, s // rec, 1] = py[alive]
    return {"traj": traj, "label": label, "N": N, "dt": dt, "npk": npk, "k0": k0,
            "sigma": sigma, "depth": depth, "wr": wr, "steps": steps}


def trails(seed, size=2000, palette=None, photo=None, particles=3200,
           reveal=None, ref=None):
    """``reveal`` in [0, 1] draws the trajectories only up to that fraction
    of the run, with a glowing head: the frames of a reveal video."""
    rng, tag = rng_for(seed, "trails")
    pal = get_palette(palette, photo, "trails", rng)
    sim = _cached(("trails", seed_bytes(seed), photo, particles),
                  lambda: _trails_sim(rng, photo, particles))
    traj, label, N, dt = sim["traj"], sim["label"], sim["N"], sim["dt"]
    npk, k0, sigma, steps = sim["npk"], sim["k0"], sim["sigma"], sim["steps"]
    depth, wr = sim["depth"], sim["wr"]
    L = Light(size)
    scale_px = size / N
    T = traj.shape[1]
    pts = traj.reshape(-1, 2) * scale_px
    rgb = np.repeat(pal(label), T, axis=0)
    ramp = np.clip(np.linspace(-0.25, 1.0, T), 0, None) ** 1.5  # fade in
    w = np.tile(ramp, particles)
    valid = ~np.isnan(pts[:-1, 0]) & ~np.isnan(pts[1:, 0])
    valid[np.arange(1, particles) * T - 1] = False
    if reveal is not None:  # the fade-in hides the first ~18%: start there
        cut = (0.18 + 0.82 * float(reveal)) * (T - 1)
        tidx = np.tile(np.arange(T, dtype=float), particles)
        valid &= tidx[1:] <= cut
        w = w * (1.0 + 2.5 * np.exp(-(((cut - tidx) / (0.03 * T)) ** 2)))
    good = ~np.isnan(pts[:, 0])
    pts[~good] = 0.0
    L.polylines(pts, rgb, 0.5 * w, valid)
    params = {"style": "trails", "seed_tag": tag, "packets": npk,
              "k0": round(k0, 4), "sigma": round(sigma, 3), "grid": N,
              "well_depth": round(depth, 4), "well_radius": round(wr, 2),
              "steps": steps, "dt": dt, "particles": particles,
              "terrain": "photo" if photo is not None else "free",
              "palette": pal.name}
    img = L.image(exposure=3.2, bloom=0.9, bg=pal(0.6), ref=ref)
    params["exposure_ref"] = L.ref
    return img, params


# --------------------------------------------------------------------------
# 3. Silk Current (Scattering field as glowing silk)
# --------------------------------------------------------------------------


def silk(seed, size=2000, palette=None, photo=None, lines=9000):
    from pipeschrod_td.scattering import (
        CROSS_PACKETS,
        D_PACKET,
        H_PACKET,
        V_PACKET,
        multi_packet_field,
    )

    if photo is None:
        raise ValueError("silk needs a photo")
    rng, tag = rng_for(seed, "silk")
    pal = get_palette(palette, photo, "silk", rng)
    N = 160
    a = np.asarray(Image.open(photo).convert("RGB").resize((N, N), Image.LANCZOS),
                   float) / 255.0
    geoms = {"cross": CROSS_PACKETS, "horizontal": (H_PACKET,),
             "vertical": (V_PACKET,), "diagonal": (D_PACKET,)}
    gname = str(rng.choice(list(geoms)))
    ux, uy, mag, W = multi_packet_field(a, N, geoms[gname])
    lum = a.mean(axis=2)
    p = ((0.25 + W) * (0.3 + mag)).ravel()
    pick = rng.choice(N * N, size=lines, p=p / p.sum())
    sy, sx = np.divmod(pick, N)
    sx = sx + rng.uniform(-0.5, 0.5, lines)
    sy = sy + rng.uniform(-0.5, 0.5, lines)
    nstep, h = 160, 0.4
    halves = []
    for sign in (1.0, -1.0):
        x, y = sx.copy(), sy.copy()
        out = np.empty((lines, nstep + 1, 2))
        out[:, 0, 0], out[:, 0, 1] = x, y
        for s in range(1, nstep + 1):
            x = x + sign * h * _bilinear(ux, x, y)
            y = y + sign * h * _bilinear(uy, x, y)
            out[:, s, 0], out[:, s, 1] = x, y
        halves.append(out)
    path = np.concatenate([halves[1][:, ::-1], halves[0][:, 1:]], axis=1)
    inside = ((path[..., 0] >= 19) & (path[..., 1] >= 19)
              & (path[..., 0] < N - 20) & (path[..., 1] < N - 20))  # no edge glow
    T = path.shape[1]
    off = float(rng.random())
    tcol = (off + 0.45 * sx / N + 0.25 * sy / N + 0.25 * _bilinear(lum, sx, sy)
            + rng.normal(0, 0.03, lines))  # colour flows across the piece
    rgb = np.repeat(pal(tcol), T, axis=0)
    m = _bilinear(mag, path[..., 0].ravel(), path[..., 1].ravel())
    taper = np.sin(np.linspace(0, np.pi, T)) ** 0.8
    w = 0.22 * (0.25 + m) ** 0.8 * np.tile(taper, lines)
    seg_ok = inside[:, :-1] & inside[:, 1:]
    flat_valid = np.concatenate([seg_ok, np.zeros((lines, 1), bool)], 1).ravel()[:-1]
    L = Light(size)
    m0 = 20  # absorbing margin and packet launch zone are cropped away
    L.polylines((path.reshape(-1, 2) - m0) * (size / (N - 1 - 2 * m0)), rgb, w,
                flat_valid)
    glow = np.power(W, 0.8)[m0:N - m0, m0:N - m0, None] * pal(off + 0.3)
    L.field(glow * 0.004)
    params = {"style": "silk", "seed_tag": tag, "beams": gname, "grid": N,
              "lines": lines, "palette": pal.name}
    return L.image(exposure=2.2, bloom=1.0, bg=pal(off)), params


# --------------------------------------------------------------------------
# 4. Resonance (square quantum billiard, degenerate eigenmodes)
# --------------------------------------------------------------------------

# Energies (n^2 + m^2) with several distinct representations: rich degeneracy.
DEGENERATE = [65, 85, 125, 130, 145, 170, 185, 205, 221, 250, 265, 325, 425]


def resonance(seed, size=2000, palette=None, photo=None):
    rng, tag = rng_for(seed, "resonance")
    pal = get_palette(palette, photo, "resonance", rng)
    E = int(rng.choice(DEGENERATE))
    pairs = [(n, m) for n in range(1, 40) for m in range(1, 40) if n * n + m * m == E]
    G = 1000
    u = (np.arange(G) + 0.5) / G
    X, Y = np.meshgrid(u, u)
    psi = np.zeros((G, G))
    coef = {}
    for n, m in pairs:
        if (m, n) in coef:
            c = coef[(m, n)]  # mirror-symmetric: D4-like order
        else:
            c = float(rng.uniform(-1, 1))
        coef[(n, m)] = c
        psi += c * np.sin(n * np.pi * X) * np.sin(m * np.pi * Y)
    A = np.abs(psi)
    amax = A.max()
    off = float(rng.random())
    L = Light(size)
    to_px = size / G
    paths, cols, wts = [], [], []
    for line in _contours(psi, 0.0):  # nodal lines: where the plate is still
        paths.append(line * to_px)
        cols.append(pal(off))
        wts.append(1.0)
    for i, lev in enumerate(amax * np.array([0.18, 0.36, 0.55, 0.75])):
        for sgn in (1, -1):
            for line in _contours(psi, sgn * lev):
                paths.append(line * to_px)
                cols.append(pal(off + 0.18 + 0.14 * i + (0.06 if sgn < 0 else 0)))
                wts.append(0.45)
    L.paths(paths, cols, wts)
    L.field(((A / amax) ** 2)[..., None] * pal(off + 0.5) * 0.01)
    params = {"style": "resonance", "seed_tag": tag, "energy_n2_m2": E,
              "modes": [list(p) for p in pairs],
              "coefficients": [round(coef[p], 4) for p in pairs], "palette": pal.name}
    return L.image(exposure=2.3, bloom=1.0, bg=pal(off)), params


# --------------------------------------------------------------------------
# 5. Quasicrystal (degenerate free-particle eigenstate, n-fold plane waves)
# --------------------------------------------------------------------------


def quasicrystal(seed, size=2000, palette=None, photo=None, theta0=0.0, ref=None,
                 phase_weight=0.4):
    """psi = sum_j exp(i k_j . r + i phi_j) with |k_j| equal and the k_j in
    an n-fold star: every term has the same energy k^2/2, so psi is an exact
    stationary state of the free Schrödinger equation. For n = 5, 7, 8, ...
    the interference is quasiperiodic, and its zeros are quantum vortices.
    A Gaussian envelope makes it a finite medallion. Time evolution
    multiplies psi by exp(-iEt): the density stays still while the phase
    lines advance by E t; ``theta0`` = E t (period pi for the line set)."""
    rng, tag = rng_for(seed, "quasicrystal")
    pal = get_palette(palette, photo, "quasicrystal", rng)
    n = int(rng.choice([5, 7, 8, 9, 10, 12]))
    rot = float(rng.uniform(0, 2 * np.pi / n))
    phases = 2 * np.pi * rng.random(n) * float(rng.choice([0.0, 0.3, 1.0]))
    k = 2 * np.pi * float(rng.uniform(2.6, 4.2))  # waves across the medallion
    G = 1000
    u = np.linspace(-1, 1, G)
    X, Y = np.meshgrid(u, u)
    psi = np.zeros((G, G), complex)
    for j in range(n):
        a = rot + 2 * np.pi * j / n
        psi += np.exp(1j * (k * (np.cos(a) * X + np.sin(a) * Y) + phases[j]))
    env = np.exp(-((X**2 + Y**2) / 0.62) ** 2)
    A = np.abs(psi) / n
    off = float(rng.random())
    L = Light(size)
    to_px = size / G
    paths, cols, wts = [], [], []
    for i, lev in enumerate(np.linspace(0.2, 0.8, 5)):
        for line in _contours(A, lev):
            e = _bilinear(env, line[:, 0], line[:, 1])
            if e.max() < 0.03:
                continue
            paths.append(line * to_px)
            cols.append(pal(off + 0.08 * i))
            wts.append(0.6 * e)
    for j, theta in enumerate(np.linspace(0, np.pi, 4)[:-1] + theta0):
        F = np.real(psi * np.exp(-1j * theta))
        for line in _contours(F, 0.0):
            e = _bilinear(env, line[:, 0], line[:, 1])
            a = _bilinear(A, line[:, 0], line[:, 1])
            if e.max() < 0.03:
                continue
            paths.append(line * to_px)
            cols.append(pal(off + 0.55 + 0.1 * j))
            wts.append(phase_weight * e * np.clip(a * 2, 0, 1))
    L.paths(paths, cols, wts)
    L.field(((A * env) ** 2)[..., None] * pal(off + 0.3) * 0.006)
    params = {"style": "quasicrystal", "seed_tag": tag, "fold": n,
              "k": round(k, 3), "rotation": round(rot, 4), "palette": pal.name}
    img = L.image(exposure=2.5, bloom=1.0, bg=pal(off), ref=ref)
    params["exposure_ref"] = L.ref
    return img, params


# --------------------------------------------------------------------------
# 6. Orbital Nebula (hydrogen superposition as a star cloud)
# --------------------------------------------------------------------------


def _hydrogen(n, l, m, R, CT, PHI):
    rho = 2 * R / n
    radial = np.exp(-rho / 2) * rho**l * laguerre(n - l - 1, 2 * l + 1, rho)
    ang = assoc_legendre(l, abs(m), CT) * np.exp(1j * m * PHI)
    return radial * ang


def orbital(seed, size=2000, palette=None, photo=None, stars=1_500_000):
    rng, tag = rng_for(seed, "orbital")
    pal = get_palette(palette, photo, "orbital", rng)
    choices = [(n, l, m) for n in range(4, 7) for l in range(2, n) for m in range(-l, l + 1)]
    idx = rng.choice(len(choices), size=int(rng.integers(2, 4)), replace=False)
    states = [choices[i] for i in idx]
    coef = rng.uniform(0.6, 1.0, len(states)) * np.exp(2j * np.pi * rng.random(len(states)))
    t = float(rng.uniform(0, 50))
    G = 176
    ext = 1.9 * max(s[0] for s in states) ** 2 + 4
    u = np.linspace(-ext, ext, G)
    X, Y, Z = np.meshgrid(u, u, u, indexing="ij")
    R = np.sqrt(X**2 + Y**2 + Z**2) + 1e-9
    CT, PHI = Z / R, np.arctan2(Y, X)
    psi = np.zeros(X.shape, complex)
    for (n, l, m), c in zip(states, coef):
        f = _hydrogen(n, l, m, R, CT, PHI)
        f /= np.sqrt((np.abs(f) ** 2).sum())
        psi += c * f * np.exp(1j * t / (2 * n * n))  # E_n = -1/(2 n^2)
    dens = np.abs(psi.ravel()) ** 2
    pick = rng.choice(dens.size, size=stars, p=dens / dens.sum())
    pts = np.stack([X.ravel()[pick], Y.ravel()[pick], Z.ravel()[pick]], 1)
    pts += rng.uniform(-0.5, 0.5, pts.shape) * (u[1] - u[0])  # full-cell jitter: no moire
    ph = np.angle(psi.ravel()[pick])
    a, b = rng.uniform(0, 2 * np.pi, 2)
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    pts = pts @ (rx @ rz).T
    slab = np.abs(pts[:, 2]) < 0.16 * ext  # a section, not a projection
    pts, ph = pts[slab], ph[slab]
    depth = (pts[:, 2] - pts[:, 2].min()) / np.ptp(pts[:, 2])
    xy = (pts[:, :2] / (2 * ext) + 0.5) * size
    rgb = pal(ph / (2 * np.pi) * 0.8 + 0.2 * depth)
    w = 0.5 + 0.5 * (1 - np.abs(depth - 0.5) * 2)
    L = Light(size)
    L.points(xy, rgb, w)
    params = {"style": "orbital", "seed_tag": tag, "states_nlm": states,
              "t": round(t, 3), "stars": stars, "palette": pal.name}
    return L.image(exposure=2.9, bloom=0.55, gamma=1.15, bg=pal(0.3)), params


# --------------------------------------------------------------------------
# 7. Wave Ribbons (1D wavepacket through time, in perspective)
# --------------------------------------------------------------------------


def ribbons(seed, size=2000, palette=None, photo=None, reveal=None, ref=None):
    """``reveal`` in [0, 1] draws the time slices up to that fraction."""
    rng, tag = rng_for(seed, "ribbons")
    pal = get_palette(palette, photo, "ribbons", rng)
    N = 1024
    x = np.linspace(-1, 1, N, endpoint=False)
    kind = str(rng.choice(["double well", "lattice", "harmonic"]))
    if kind == "double well":
        V = 900 * (x**2 - 0.2) ** 2
    elif kind == "lattice":
        V = 140 * np.cos(2 * np.pi * x * rng.integers(3, 7)) + 250 * x**2
    else:
        V = 600 * x**2
    x0, k0, s0 = float(rng.uniform(-0.5, -0.2)), float(rng.uniform(15, 40)), \
        float(rng.uniform(0.05, 0.09))
    psi = np.exp(-((x - x0) ** 2) / (2 * s0 * s0) + 1j * k0 * x).astype(complex)
    psi /= np.sqrt((np.abs(psi) ** 2).sum())
    k = 2 * np.pi * np.fft.fftfreq(N, d=x[1] - x[0])
    dt, slices, sub = 4e-5, 150, 12
    expT, expV = np.exp(-0.5j * k * k * dt), np.exp(-0.5j * V * dt)
    frames = []
    for _ in range(slices):
        for _ in range(sub):
            psi = expV * np.fft.ifft(expT * np.fft.fft(expV * psi))
        frames.append(psi.copy())
    F = np.array(frames) / np.abs(frames).max()
    L = Light(size)
    paths, cols, wts = [], [], []
    for i, f in enumerate(F):
        grow = 1.0 if reveal is None else float(np.clip(reveal * slices - i, 0, 1))
        if grow <= 0:
            continue
        s = i / (slices - 1)
        depth = 0.45 + 0.75 * s  # far (small) to near (large)
        cx = 0.5 * size
        base = size * (0.22 + 0.62 * s)
        xs = cx + x * 0.46 * size * depth
        amp = np.abs(f)
        for part, shift in ((f.real, 0.0), (f.imag, 0.5)):
            ys = base - part * 0.16 * size * depth
            paths.append(np.stack([xs, ys], 1))
            cols.append(pal(0.15 + 0.6 * s + shift))
            wts.append(grow * (0.15 + 0.55 * s) * (0.03 + amp / amp.max()) ** 0.7)
    L.paths(paths, cols, wts)
    params = {"style": "ribbons", "seed_tag": tag, "potential": kind,
              "x0": round(x0, 3), "k0": round(k0, 2), "sigma": round(s0, 3),
              "slices": slices, "palette": pal.name}
    img = L.image(exposure=2.3, bloom=1.1, bg=pal(0.4), ref=ref)
    params["exposure_ref"] = L.ref
    return img, params


# --------------------------------------------------------------------------
# 8. Wavefront Portrait (a matter wave refracted by the photo)
# --------------------------------------------------------------------------


def wavefront(seed, size=2000, palette=None, photo=None, lines=56, subject="bright",
              reveal=None, ref=None):
    """The paraxial wave equation is Schrödinger's equation with distance z
    as time: i dpsi/dz = -(1/2k) d2psi/dx2 + V psi. A plane wave enters the
    photo, whose brightness is the potential V = +beta * L, and is
    propagated row by row (split-step FFT). Its wavefronts, the lines
    Re(psi e^{i kappa z}) = 0, bend and crowd around every feature of the
    face. The geometry of each line is the computed wave; the one display
    rule is that a line glows with the photo's own brightness beneath it,
    so the subject stays legible. ``reveal`` in [0, 1] draws only what the
    wave has reached: the frames of a sweep video."""
    if photo is None:
        raise ValueError("wavefront needs a photo")
    from PIL import ImageOps

    rng, tag = rng_for(seed, "wavefront")
    pal = get_palette(palette, photo, "wavefront", rng)
    N = 720
    # tall portraits crop towards the upper third, where faces are
    img = ImageOps.fit(Image.open(photo).convert("L"), (N, N), Image.LANCZOS,
                       centering=(0.5, 0.3))
    lum = cv2.GaussianBlur(np.asarray(img, np.float32) / 255.0, (0, 0), 1.2)
    lo, hi = np.percentile(lum, [2, 98])
    lum = np.clip((lum - lo) / max(hi - lo, 1e-6), 0, 1)
    # "bright": light falls on the subject (portraits on dark or mid
    # backgrounds); "dark": a dark subject on a light background.
    glow = lum if subject == "bright" else 1.0 - lum
    turns = int(rng.integers(4))  # propagation direction, 90-degree steps
    # The potential is the photo smoothed to its large forms: the phase lag
    # is tens of pi, so any fine texture (skin, canvas weave, JPEG blocks)
    # would make the fronts shiver. Line brightness keeps the fine detail.
    V_img = np.rot90(cv2.GaussianBlur(glow, (0, 0), 9.0), turns)
    k = 90.0  # paraxial wavenumber (px^-1): near the geometric-optics limit
    beta = float(rng.uniform(17, 25)) * np.pi / N  # total phase lag, in pi
    # tilted fronts: a whole number of periods across, so the periodic
    # transverse grid has no seam
    tilt = 2 * np.pi * int(rng.integers(-int(0.5 * lines), int(0.5 * lines) + 1)) / N
    def propagate():
        x = np.arange(N)
        kx = 2 * np.pi * np.fft.fftfreq(N)
        prop = np.exp(-0.5j * kx**2 / k)  # dz = 1
        psi = np.exp(1j * tilt * x).astype(complex)
        field = np.empty((N, N), complex)
    # V = +beta * L: a repulsive potential defocuses, so the wave forms no
    # caustics (an attractive one lenses, rays cross, and the crossing
    # interference ripples every line). exp(-i V dz/2) per half step.
        for z in range(N):
            psi *= np.exp(-0.5j * beta * V_img[z])
            psi = np.fft.ifft(prop * np.fft.fft(psi))
            psi *= np.exp(-0.5j * beta * V_img[z])
            field[z] = psi
        return np.rot90(field, -turns)

    field = _cached(("wavefront", seed_bytes(seed), photo, lines, subject), propagate)
    zz = np.rot90(np.broadcast_to(np.arange(N, dtype=float)[:, None], (N, N)), -turns)
    kappa = 2 * np.pi * lines / N
    F = np.real(field * np.exp(1j * kappa * zz))
    off = float(rng.random())
    L = Light(size)
    to_px = size / N
    paths, cols, wts = [], [], []
    for line in _contours(F, 0.0):
        sx, sy = line[:, 0], line[:, 1]
        sub = _bilinear(glow, sx, sy)
        if sub.max() < 0.12:
            continue
        wt = np.clip((sub - 0.04) / 0.96, 0, 1) ** 1.25
        if reveal is not None:  # only what the wave has reached, front aglow
            z = _bilinear(zz, sx, sy)
            front = float(reveal) * (N + 40) - 20
            wt = wt * np.clip((front - z) / 8 + 0.5, 0, 1) * (
                1 + 2.0 * np.exp(-(((z - front) / 10) ** 2)))
            if wt.max() <= 0:
                continue
        paths.append(line * to_px)
        cols.append(pal(off + 0.7 * sx / N + 0.45 * sy / N + 0.2 * sub))
        wts.append(wt)
    L.paths(paths, cols, wts)
    params = {"style": "wavefront", "seed_tag": tag, "grid": N,
              "direction_quarter_turns": turns, "beta_phase_total_pi":
              round(beta * N / np.pi, 2), "k": k, "lines": lines,
              "subject": subject, "palette": pal.name}
    img = L.image(exposure=2.6, bloom=0.8, bg=pal(off), ref=ref)
    params["exposure_ref"] = L.ref
    return img, params


STYLES = {
    "mandala": mandala,
    "trails": trails,
    "silk": silk,
    "resonance": resonance,
    "quasicrystal": quasicrystal,
    "orbital": orbital,
    "ribbons": ribbons,
    "wavefront": wavefront,
}
NEEDS_PHOTO = {"silk", "wavefront"}


def render(style, seed, size=2000, palette=None, photo=None, **extra):
    """Render one piece. Returns (PIL image, params). ``extra`` passes
    style options such as ``t``, ``theta0``, ``reveal`` and ``ref``."""
    fn = STYLES[style]
    kwargs = {"size": size, "photo": photo, **extra}
    if palette is not None:
        kwargs["palette"] = palette
    return fn(seed, **kwargs)


def main(argv=None):
    import argparse
    import json
    import os

    ap = argparse.ArgumentParser(description="QRödinger Luminous art")
    ap.add_argument("style", choices=sorted(STYLES) + ["all"])
    ap.add_argument("--seed", help="a name or message (default: the photo's bytes)")
    ap.add_argument("--photo", help="photo for terrain and/or palette")
    ap.add_argument("--palette", help=f"one of {sorted(PALETTES)} or 'photo'")
    ap.add_argument("--size", type=int, default=2000)
    ap.add_argument("--out", default="luminous")
    args = ap.parse_args(argv)
    if args.seed is None and args.photo is None:
        ap.error("give --seed or --photo")
    if args.seed is not None:
        seed = args.seed
    else:
        with open(args.photo, "rb") as f:
            seed = f.read()
    os.makedirs(args.out, exist_ok=True)
    styles = sorted(STYLES) if args.style == "all" else [args.style]
    for st in styles:
        if st in NEEDS_PHOTO and not args.photo:
            print(f"skip {st}: needs --photo")
            continue
        img, params = render(st, seed, args.size, args.palette, args.photo)
        path = os.path.join(args.out, f"{st}.png")
        img.save(path)
        with open(os.path.join(args.out, f"{st}.json"), "w") as f:
            json.dump(params, f, indent=1, default=str)
        print(st, "->", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
