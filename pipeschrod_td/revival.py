"""
PipeSchrod-TD . revival
=======================
Harmonic-oscillator eigenbasis expansion for the QRodinger Revival
States engine. A photo's brightness becomes a wavefunction amplitude,
expanded in 2D Hermite modes (stable three-term recurrence). Phases
evolve as exp(-i(m+n)t): at t = T/2 the state is the point-reflected
photo, at t = T it revives.

Validated configuration (Phase 3 — docs/validation-2026-12-18.md):
the basis is sampled on an internal fine grid with the extent matched
to the highest mode's turning point, sqrt(2M+1). Measured at the
defaults (M=100, extent 14.2, grid 1024) on a detailed test image:
Gram deviation from identity <= 0.01, norm drift over a full period
<= 7e-4, and 96.3% of the photo's norm captured by the subspace; the
capture fraction is reported per image as ``engine.capture``. The
evolution is the exact evolution of the photo's *projection* onto
that subspace, up to those measured residuals — not the exact
evolution of the unprojected photo, and customer-facing text must
not claim otherwise.

``HarmonicRevival.legacy(...)`` reproduces the configuration the
published RV-01..06 pieces were rendered with (M=56, extent 3.4,
grid = photo size). That configuration is measurably flawed — Gram
deviation 0.93, t=0 representation error 58%, norm wobble up to 56%
(see the validation report) — and is kept only so the published
pieces remain exactly reproducible. New work must use the defaults.
"""
import numpy as np
from PIL import Image


def hermite_basis(N, M, extent=3.4):
    """First M 1D harmonic-oscillator eigenfunctions on an N-grid."""
    u = np.linspace(-extent, extent, N)
    Phi = np.zeros((N, M))
    Phi[:, 0] = np.pi ** -0.25 * np.exp(-u ** 2 / 2)
    if M > 1: Phi[:, 1] = np.sqrt(2) * u * Phi[:, 0]
    for n in range(1, M - 1):
        Phi[:, n + 1] = np.sqrt(2.0 / (n + 1)) * u * Phi[:, n] - np.sqrt(n / (n + 1.0)) * Phi[:, n - 1]
    Phi /= np.sqrt((Phi ** 2).sum(axis=0, keepdims=True))
    return Phi


def overlap(a, b):
    return float(abs(np.vdot(a, b)) ** 2 / ((np.abs(a) ** 2).sum() * (np.abs(b) ** 2).sum()))


def _resize(field, size):
    """Resize a float field with PIL (mode F keeps full precision)."""
    if field.shape[0] == size:
        return field
    img = Image.fromarray(field.astype(np.float32), mode="F")
    return np.asarray(img.resize((size, size), Image.LANCZOS), dtype=float)


class HarmonicRevival:
    """A luminance map as a quantum state of the 2D harmonic oscillator.

    The state lives on an internal ``grid`` x ``grid`` mesh; the photo
    is upsampled onto it, projected onto the first ``modes`` Hermite
    modes per axis (sampled out to ``extent``), and evolved there.
    ``density(phase)`` returns the density resampled to the photo's
    own size unless ``out_size`` says otherwise.
    """

    def __init__(self, luminance, modes=100, extent=None, grid=1024):
        luminance = np.asarray(luminance, dtype=float)
        self.photo_size = luminance.shape[0]
        self.N = max(int(grid), self.photo_size)
        self.M = int(modes)
        # Turning point of mode M-1 is sqrt(2M-1); the extent must
        # cover it or the sampled modes are truncated shapes whose
        # Gram matrix is far from the identity (the legacy flaw).
        self.extent = float(extent) if extent is not None else float(np.sqrt(2 * self.M + 1) + 0.5)
        lum = _resize(luminance, self.N)
        psi0 = np.sqrt(np.clip(lum, 0, None))
        psi0 /= np.sqrt((psi0 ** 2).sum())
        self.psi0 = psi0
        self.Phi = hermite_basis(self.N, self.M, extent=self.extent)
        gram = self.Phi.T @ self.Phi
        self.gram_error = float(np.abs(gram - np.eye(self.M)).max())
        self.C = self.Phi.T @ psi0 @ self.Phi
        n = np.arange(self.M)
        self.E = (n[:, None] + n[None, :]).astype(float)
        # Fraction of the photo's norm the subspace captures; the
        # honest headline number for any piece made with this engine.
        self.capture = float((np.abs(self.state(0.0)) ** 2).sum())

    @classmethod
    def legacy(cls, luminance, modes=56):
        """The published-pieces configuration (extent 3.4, photo grid).

        Reproducibility only — see the module docstring for its
        measured flaws. Do not use for new pieces.
        """
        return cls(luminance, modes=modes, extent=3.4,
                   grid=np.asarray(luminance).shape[0])

    def state(self, phase):
        """Wavefunction at phase = t/T in [0, 1], on the internal grid."""
        return self.Phi @ (self.C * np.exp(-1j * self.E * 2 * np.pi * phase)) @ self.Phi.T

    def density(self, phase, out_size=None):
        d = np.abs(self.state(phase)) ** 2
        # Lanczos resampling of a non-negative field can ring slightly
        # below zero; a density is non-negative by definition.
        return np.clip(_resize(d, self.photo_size if out_size is None
                               else out_size), 0, None)

    def fidelity(self, phase):
        """Overlap of the evolved state with the initial photo state."""
        return overlap(self.state(phase), self.psi0)
