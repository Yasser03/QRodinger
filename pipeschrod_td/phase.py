"""
PipeSchrod-TD . phase
=====================
Companion RENDER for states produced by PipeSchrod / PipeSchrod-TD.

This module contains no physics and solves nothing. It takes a
complex wavefunction psi computed by our own solvers (the 1D
bound-state solver of PipeSchrod, the split-operator scattering
propagation or the harmonic eigenbasis expansion of PipeSchrod-TD)
and maps it to an image with the classic domain-colouring DISPLAY
rule:

    hue        = arg(psi)            (phase -> colour wheel)
    brightness = 0.65 + 0.35 * (0.5 + 0.5*cos(detail * log1p(|psi|)))
    saturation = 0.95

The logarithmic brightness contours make nodal lines (psi = 0) and
phase domains visible — structure that a |psi|**2 density render
discards. The mathematics that produces psi is unchanged; only its
portrait is new.
"""
import numpy as np
from matplotlib.colors import hsv_to_rgb


def thermal_density(density):
    """Render a |psi|**2 density with the Revival States thermal
    palette (the one the registered RV stills use). Display only."""
    density = np.asarray(density, dtype=float)
    q = np.sqrt(density / (density.max() + 1e-12))
    rgb = np.stack([np.clip(1.9 * q - 0.22, 0, 1),
                    np.clip(1.55 * q - 0.52, 0, 1),
                    np.clip(1.25 * q - 0.82, 0, 1) + 0.35 * q ** 2],
                   axis=-1)
    return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)


def domain_color(psi, detail=10.0):
    """Render a complex wavefunction as an RGB uint8 image.

    psi: 2D complex array from a PipeSchrod(-TD) solver.
    detail: frequency of the logarithmic |psi| brightness contours.
    """
    psi = np.asarray(psi)
    mag, ph = np.abs(psi), np.angle(psi)
    hue = (ph + np.pi) / (2 * np.pi)
    scaled = mag / (mag.max() + 1e-300) * 20.0
    bright = 0.65 + 0.35 * (0.5 + 0.5 * np.cos(detail * np.log1p(scaled)))
    hsv = np.stack([hue, np.full_like(hue, 0.95), bright], axis=-1)
    return (hsv_to_rgb(hsv) * 255).astype(np.uint8)
