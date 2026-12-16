"""
PipeSchrod-TD . revival
=======================
Exact harmonic-oscillator eigenbasis expansion for the QRodinger
Revival States engine. A photo's brightness becomes a wavefunction
amplitude, expanded in 2D Hermite modes (stable three-term
recurrence, discrete orthonormal convention). Phases evolve as
exp(-i(m+n)t): at t=pi the state is the point-reflected photo, at
t=2pi it revives. Numerics identical to the published pieces.
"""
import numpy as np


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


class HarmonicRevival:
    """A luminance map as a quantum state of the 2D harmonic oscillator."""

    def __init__(self, luminance, modes=56):
        self.N = luminance.shape[0]
        self.M = modes
        psi0 = np.sqrt(np.clip(luminance, 0, None))
        psi0 /= np.sqrt((psi0 ** 2).sum())
        self.psi0 = psi0
        self.Phi = hermite_basis(self.N, modes)
        self.C = self.Phi.T @ psi0 @ self.Phi
        n = np.arange(modes)
        self.E = (n[:, None] + n[None, :]).astype(float)

    def state(self, phase):
        """Wavefunction at phase = t/T in [0, 1]."""
        return self.Phi @ (self.C * np.exp(-1j * self.E * 2 * np.pi * phase)) @ self.Phi.T

    def density(self, phase):
        return np.abs(self.state(phase)) ** 2

    def fidelity(self, phase):
        """Overlap of the evolved state with the initial state."""
        return overlap(self.state(phase), self.state(0.0))
