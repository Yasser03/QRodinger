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

def propagate(N, V, x0, y0, kx, ky, steps=760, dt=0.055, sigma=13.0):
    x = np.arange(N); X, Y = np.meshgrid(x, x)
    psi = np.exp(-((X-x0)**2 + (Y-y0)**2) / (2*sigma**2)) * np.exp(1j*(kx*X + ky*Y))
    psi = psi.astype(complex); psi /= np.sqrt((np.abs(psi)**2).sum())
    kk = 2*np.pi*np.fft.fftfreq(N, d=1.0); KX, KY = np.meshgrid(kk, kk)
    expT = np.exp(-0.5j*(KX**2 + KY**2)*dt)
    edge = np.minimum(np.minimum(X, N-1-X), np.minimum(Y, N-1-Y)) / 14.0
    absorb = np.clip(edge, 0, 1) ** 0.35
    Jx = np.zeros((N, N)); Jy = np.zeros((N, N)); W = np.zeros((N, N))
    for s in range(steps):
        psi *= np.exp(-0.5j*V*dt)
        psi = np.fft.ifft2(expT * np.fft.fft2(psi))
        psi *= np.exp(-0.5j*V*dt) * absorb
        if s % 3 == 0:
            gy, gx = np.gradient(psi)
            Jx += np.imag(np.conj(psi)*gx); Jy += np.imag(np.conj(psi)*gy)
            W += np.abs(psi)**2
    return Jx, Jy, W

def scatter_art(src, N=160):
    img = Image.open(src).convert("RGB").resize((N, N), Image.LANCZOS)
    a = np.asarray(img).astype(float) / 255.0
    lum = a.mean(axis=2)
    V = 0.42 * lum
    Jx1, Jy1, W1 = propagate(N, V, 18, N*0.45, 0.55, 0.0)
    Jx2, Jy2, W2 = propagate(N, V, N*0.55, 18, 0.0, 0.55)
    Jx, Jy, W = Jx1+Jx2, Jy1+Jy2, W1+W2
    mag = np.hypot(Jx, Jy); nrm = mag + 1e-12
    return a, Jx/nrm, Jy/nrm, mag/(mag.max()+1e-12), W/(W.max()+1e-12)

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
