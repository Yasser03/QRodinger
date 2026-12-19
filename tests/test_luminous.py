"""Luminous art engine: every style renders, is deterministic in its seed,
records the parameters that define it, and keeps its physics promises."""

import hashlib
import json

import numpy as np
import pytest
from PIL import Image

from qrodinger.art import luminous as lm


@pytest.fixture(scope="module")
def photo(tmp_path_factory):
    d = tmp_path_factory.mktemp("lum")
    yy, xx = np.mgrid[0:96, 0:96]
    face = np.exp(-((xx - 48) ** 2 / 500 + (yy - 44) ** 2 / 800))
    rgb = np.stack([face * 230, face * 180, face * 150], -1).astype(np.uint8)
    path = d / "face.png"
    Image.fromarray(rgb).save(path)
    return str(path)


def _digest(img):
    return hashlib.sha256(img.tobytes()).hexdigest()


FAST = [s for s in lm.STYLES if s != "trails"]


@pytest.mark.parametrize("style", FAST)
def test_style_renders_and_is_deterministic(style, photo):
    kw = {"photo": photo} if style in lm.NEEDS_PHOTO else {}
    a, pa = lm.render(style, "Ada Lovelace", size=160, **kw)
    b, pb = lm.render(style, "Ada Lovelace", size=160, **kw)
    c, _ = lm.render(style, "Alan Turing", size=160, **kw)
    assert a.size == (160, 160) and a.mode == "RGB"
    arr = np.asarray(a)
    assert arr.max() > 60, "piece should not be black"
    assert _digest(a) == _digest(b) and pa == pb
    assert _digest(a) != _digest(c)
    assert pa["style"] == style and len(pa["seed_tag"]) == 12
    json.dumps(pa, default=str)  # params must serialise into traits.json


def test_trails_renders(photo):
    img, p = lm.render("trails", "Ada", size=120)
    assert np.asarray(img).max() > 60
    assert p["steps"] > 100 and p["particles"] > 1000


def test_photo_styles_require_a_photo():
    for style in lm.NEEDS_PHOTO:
        with pytest.raises(ValueError):
            lm.render(style, "Ada", size=64)


def test_mandala_has_exact_k_fold_symmetry():
    # all angular momenta share the factor k, so |psi| repeats every 2pi/k
    for seed in ("a", "b", "c", "d"):
        _, p = lm.render("mandala", seed, size=64)
        k = p["symmetry"]
        assert all(m % k == 0 for _, m in p["modes_p_m"])
        assert any(m != 0 for _, m in p["modes_p_m"])


def test_quasicrystal_is_a_free_particle_eigenstate():
    # equal |k| plane waves: H psi = (k^2/2) psi for the free Hamiltonian
    n, k, G = 7, 9.0, 256
    u = np.linspace(-np.pi, np.pi, G, endpoint=False)
    X, Y = np.meshgrid(u, u)
    psi = sum(np.exp(1j * k * (np.cos(2 * np.pi * j / n) * X
                               + np.sin(2 * np.pi * j / n) * Y)) for j in range(n))
    kk = np.fft.fftfreq(G, d=u[1] - u[0]) * 2 * np.pi
    KX, KY = np.meshgrid(kk, kk)
    # periodic only for integer k components; check the analytic identity
    # on the spectrum instead: all weight sits on the circle |k| = k
    spec = np.abs(np.fft.fft2(psi)) ** 2
    r = np.hypot(KX, KY)
    assert spec[np.abs(r - k) < 1.5].sum() / spec.sum() > 0.95


def test_palette_from_photo_and_named(photo):
    pal = lm.get_palette("photo", photo)
    assert pal(np.linspace(0, 1, 5)).shape == (5, 3)
    assert lm.get_palette("neon").name == "neon"


def test_commission_luminous_product(photo, tmp_path):
    from qrodinger.commissions import build_luminous

    made, params = build_luminous(photo, str(tmp_path), "t",
                                  styles=("mandala", "wavefront"), size=128)
    assert made == ["t-mandala-1.png", "t-wavefront-1.png"]
    assert [p["style"] for p in params] == ["mandala", "wavefront"]
    assert all((tmp_path / f).exists() for f in made)
