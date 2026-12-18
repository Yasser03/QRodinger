"""
PipeSchrod-TD . scattering
==========================
2D time-dependent Schroedinger propagation for the QRodinger
Scattering Art engine: Gaussian wavepackets crossing a potential
terrain, split-operator FFT, time-integrated probability current.

Units: hbar = m = 1. The numerics here are the exact operations the
published Scattering Art pieces were rendered with (verified
byte-identical against the pre-package engine).
"""
import numpy as np
from PIL import Image


def luminance_potential(rgb, vmax=0.42):
    """Photo luminance -> potential terrain V(x, y) = vmax * L."""
    lum = rgb.mean(axis=2)
    return vmax * lum


def propagate_wavepacket(N, V, x0, y0, kx, ky, steps=760, dt=0.055, sigma=13.0):
    """Propagate one Gaussian wavepacket through V; return the
    time-integrated probability current (Jx, Jy) and density weight W."""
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


def scattering_field(rgb, N=160):
    """Two wavepackets (horizontal + vertical) over the photo terrain.
    Returns (unit current ux, uy; current magnitude; density weight),
    all normalised exactly as the original engine normalised them.

    The photo is resampled to N x N first (previously the caller had
    to do this; any other size crashed inside the propagation). The
    artwork is a fixed-resolution simulation: the thread pattern is
    resolution-sensitive (docs/validation-2026-12-18.md), so N and
    the propagation parameters are part of a piece's definition."""
    rgb = np.asarray(Image.fromarray(
        (np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert("RGB")
        .resize((N, N), Image.LANCZOS), dtype=float) / 255.0
    V = luminance_potential(rgb)
    Jx1, Jy1, W1 = propagate_wavepacket(N, V, 18, N*0.45, 0.55, 0.0)
    Jx2, Jy2, W2 = propagate_wavepacket(N, V, N*0.55, 18, 0.0, 0.55)
    Jx, Jy, W = Jx1+Jx2, Jy1+Jy2, W1+W2
    mag = np.hypot(Jx, Jy); nrm = mag + 1e-12
    return Jx/nrm, Jy/nrm, mag/(mag.max()+1e-12), W/(W.max()+1e-12)
