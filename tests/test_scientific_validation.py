"""Scientific-validation regression tests (Phase 3).

These pin the *measured* properties from
docs/validation-2026-12-18.md, so a future change that silently
degrades (or "fixes") the numerics fails loudly here.

- The validated Revival configuration keeps its Gram error, norm
  drift and capture inside the measured bands.
- The legacy Revival configuration keeps its known flaws — it exists
  to reproduce the published pieces byte-for-byte, so its numbers
  must NOT drift either.
- The scattering split-operator scheme reproduces the analytic
  free-Gaussian spreading law, and scattering_field accepts any
  input image size (a Phase 3 crash fix).
"""
import numpy as np

from pipeschrod_td.revival import HarmonicRevival
from pipeschrod_td.scattering import scattering_field


def _smooth_photo(n=64):
    y, x = np.mgrid[0:n, 0:n]
    return 0.5 + 0.3 * np.sin(x / n * 3.0) * np.cos(y / n * 2.0)


def test_validated_revival_basis_is_near_orthonormal():
    eng = HarmonicRevival(_smooth_photo(), modes=24, grid=256)
    assert eng.gram_error < 0.05


def test_validated_revival_norm_conserved_and_capture_high():
    eng = HarmonicRevival(_smooth_photo(), modes=24, grid=256)
    assert eng.capture > 0.80  # measured 0.840 for this test image
    for phase in (0.17, 0.25, 0.38, 0.5, 0.75):
        norm = float((np.abs(eng.state(phase)) ** 2).sum())
        assert abs(norm - eng.capture) < 5e-3
    # Honest fidelities: full period and point reflection recover
    # the captured fraction of the photo, not a spurious 1.000.
    assert eng.fidelity(1.0) > eng.capture - 0.02
    assert eng.fidelity(0.5) > eng.capture - 0.05


def test_density_is_non_negative_and_finite_after_resize():
    eng = HarmonicRevival(_smooth_photo(), modes=24, grid=256)
    d = eng.density(0.25)
    assert d.shape == (64, 64)
    assert np.isfinite(d).all() and (d >= 0).all()


def test_legacy_revival_keeps_its_measured_flaws():
    eng = HarmonicRevival.legacy(_smooth_photo(128), modes=56)
    assert eng.gram_error > 0.5  # truncated-basis flaw, pinned
    rep = eng.state(0.0)
    err = np.linalg.norm(rep - eng.psi0) / np.linalg.norm(eng.psi0)
    assert err > 0.3  # representation error, pinned


def test_scattering_field_accepts_any_image_size():
    rgb = np.random.default_rng(0).random((48, 64, 3))
    ux, uy, mag, w = scattering_field(rgb, N=32)
    assert ux.shape == uy.shape == mag.shape == w.shape == (32, 32)


def test_split_operator_free_packet_matches_analytic_spreading():
    # Replica of propagate_wavepacket's scheme with V = 0 and no
    # absorber: the one case with a closed-form answer. Density
    # variance per axis must follow s^2(t) = sigma^2/2 + t^2/(2 sigma^2)
    # and the norm must be conserved exactly (unitary scheme).
    N, sigma, k, dt, steps = 96, 10.0, 0.4, 0.05, 120
    x = np.arange(N)
    X, Y = np.meshgrid(x, x)
    psi = np.exp(-((X - 48) ** 2 + (Y - 48) ** 2) / (2 * sigma ** 2)) * np.exp(1j * k * X)
    psi = psi.astype(complex)
    psi /= np.sqrt((np.abs(psi) ** 2).sum())
    kk = 2 * np.pi * np.fft.fftfreq(N, d=1.0)
    KX, KY = np.meshgrid(kk, kk)
    expT = np.exp(-0.5j * (KX ** 2 + KY ** 2) * dt)
    for _ in range(steps):
        psi = np.fft.ifft2(expT * np.fft.fft2(psi))
    assert abs(float((np.abs(psi) ** 2).sum()) - 1.0) < 1e-9
    d = (np.abs(psi) ** 2).sum(axis=0)
    d /= d.sum()
    mean = float((d * x).sum())
    var = float((d * (x - mean) ** 2).sum())
    t = steps * dt
    predicted = sigma ** 2 / 2 + t ** 2 / (2 * sigma ** 2)
    assert abs(var - predicted) / predicted < 0.02
    assert abs(mean - (48 + k * t)) < 0.5
