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
    return multi_packet_field(rgb, N, CROSS_PACKETS)


# Packet geometries at the defined resolution, as (x0, y0, kx, ky).
# The cross pair is the original engine's configuration, unchanged.
H_PACKET = (18, None, 0.55, 0.0)        # y0 = 0.45 * N
V_PACKET = (None, 18, 0.0, 0.55)        # x0 = 0.55 * N
D_PACKET = (18, 18, 0.39, 0.39)         # |k| = 0.55, diagonal
CROSS_PACKETS = (H_PACKET, V_PACKET)


def multi_packet_field(rgb, N, packets):
    """Probability-current field for an arbitrary set of packets over
    the photo terrain. ``packets`` are (x0, y0, kx, ky) tuples; a None
    coordinate means 0.45*N (for y0) or 0.55*N (for x0), matching the
    original engine's placement. Same normalisation as
    scattering_field, which is exactly multi_packet_field(CROSS)."""
    V = luminance_potential(rgb)
    Jx = Jy = W = None
    for (x0, y0, kx, ky) in packets:
        jx, jy, w = propagate_wavepacket(
            N, V,
            0.55 * N if x0 is None else x0,
            0.45 * N if y0 is None else y0,
            kx, ky)
        if Jx is None:
            Jx, Jy, W = jx, jy, w
        else:
            Jx, Jy, W = Jx + jx, Jy + jy, W + w
    mag = np.hypot(Jx, Jy); nrm = mag + 1e-12
    return Jx/nrm, Jy/nrm, mag/(mag.max()+1e-12), W/(W.max()+1e-12)
