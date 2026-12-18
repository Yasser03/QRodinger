"""Text -> Cornell potential -> radial Schrödinger spectrum.

The vCard (or any payload) is hashed with SHA-256; hash bytes set the
Cornell parameters; PipeSchrod's FGH solver returns the bound-state
energies (the payload's *quantum fingerprint*) and wavefunctions.
"""

import hashlib

import numpy as np
from PIL import Image

# Solver grid used by every published piece. Part of each piece's
# definition: changing it changes every fingerprint.
N_GRID = 200
R_MAX = 20.0


def hash_to_potential(vcard: str):
    """Deterministically derive Cornell-potential parameters from the text.

    SHA-256 bytes are mapped into physically sane ranges so every distinct
    card gets a distinct (but always bound-state-supporting) quantum system.
    """
    d = hashlib.sha256(vcard.encode("utf-8")).digest()
    u = lambda i: int.from_bytes(d[i : i + 2], "big") / 65535.0  # uniform [0,1]
    alpha = 0.30 + 0.40 * u(0)  # strong coupling      in [0.30, 0.70]
    b = 0.10 + 0.15 * u(2)  # string tension       in [0.10, 0.25]
    mass = 1.00 + 4.00 * u(4)  # quark masses m1 = m2 in [1.0, 5.0]
    return alpha, b, mass


def solve_radial(potential, mass, n_grid=N_GRID, rmax=R_MAX):
    """Run PipeSchrod for any potential step (Cornell, Morse, ...) with
    equal masses m1 = m2 = ``mass``. Returns the raw PipeSchrod result.

    Single home for the solver pipeline that the CLI, the Eigenstate
    pilot (node counting) and the Classics builder used to each spell
    out separately.
    """
    from pipeschrod import PipeSchrod
    from pipeschrod.steps import Grid, Solve

    pipe = (
        PipeSchrod(m1=mass, m2=mass) >> potential >> Grid(N=n_grid, rmax=rmax)
        >> Solve("FGH")
    )
    return pipe.result


def solve_schrodinger(alpha, b, mass, n_grid=N_GRID, rmax=R_MAX, state=0):
    """Solve the radial Schrödinger equation with pipeschrod (FGH solver).

    ``state`` selects the bound state whose |psi(r)|^2 paints the modules:
    0 is the nodeless ground state; excited states (1, 2, ...) have radial
    nodes, so the modules shrink in rings where the density vanishes.

    Returns (r_grid, |psi_state(r)|^2 normalised to peak 1, bound energies).
    """
    from pipeschrod.steps import Cornell

    res = solve_radial(Cornell(alpha=alpha, b=b), mass, n_grid, rmax)
    if not 0 <= state < len(res.bound_psi):
        raise ValueError(
            f"state={state} but this potential has "
            f"{len(res.bound_psi)} bound states (0..{len(res.bound_psi) - 1})"
        )
    r = np.asarray(res.r, dtype=float)
    psi = np.asarray(res.bound_psi[state], dtype=float)
    density = psi**2
    density /= density.max()
    energies = np.asarray(res.bound_energies, dtype=float)
    return r, density, energies


def count_nodes(alpha, b, mass, state):
    """Radial nodes (interior sign changes) of bound state ``state``."""
    from pipeschrod.steps import Cornell

    res = solve_radial(Cornell(alpha=alpha, b=b), mass)
    psi = np.asarray(res.bound_psi[state], dtype=float)
    signs = np.sign(psi[1:])  # skip the r=0 boundary point
    signs = signs[signs != 0]
    return int(np.sum(signs[1:] != signs[:-1]))


def photo_brightness_profile(photo_path, bands=16):
    """Average brightness per horizontal band of the photo, smoothed.

    NOTE (planned extension): this profile is the natural candidate for a
    data-driven potential V(r) — 'your face as a potential well'. In this
    prototype the solver input is the hash-derived Cornell potential and the
    photo is used only for the halftone overlay, but the profile is computed
    and reported so the extension has a concrete starting point.
    """
    if bands < 1:
        raise ValueError("bands must be a positive integer")

    img = Image.open(photo_path).convert("L")
    arr = np.asarray(img, dtype=float) / 255.0
    if arr.shape[0] < bands:
        profile = np.array([arr.mean()])
    else:
        profile = np.array([band.mean() for band in np.array_split(arr, bands, axis=0)])
    # light smoothing (3-point moving average)
    kernel = np.array([0.25, 0.5, 0.25])
    padded = np.pad(profile, 1, mode="edge")
    return np.convolve(padded, kernel, mode="valid")


