"""Luminous motion: loops close exactly, reveals grow, videos encode."""

import shutil
import subprocess

import numpy as np
import pytest
from PIL import Image

from qrodinger.art import motion
from qrodinger.art.luminous import render


def test_mandala_loop_closes_exactly():
    # integer energies: psi(t + 2 pi) = psi(t) up to a global phase
    _, p = render("mandala", "Ada", size=96)
    a, _ = render("mandala", "Ada", size=96, t=p["t"], ref=p["exposure_ref"])
    b, _ = render("mandala", "Ada", size=96, t=p["t"] + 2 * np.pi,
                  ref=p["exposure_ref"])
    diff = np.abs(np.asarray(a, int) - np.asarray(b, int))
    assert diff.max() <= 2


def test_quasicrystal_density_is_stationary_phase_moves():
    a, p = render("quasicrystal", "Ada", size=96, theta0=0.0)
    b, _ = render("quasicrystal", "Ada", size=96, theta0=np.pi,
                  ref=p["exposure_ref"])
    c, _ = render("quasicrystal", "Ada", size=96, theta0=np.pi / 3,
                  ref=p["exposure_ref"])
    assert np.abs(np.asarray(a, int) - np.asarray(b, int)).max() <= 2  # period pi
    assert np.abs(np.asarray(a, int) - np.asarray(c, int)).max() > 10


def test_reveal_grows_light():
    _, p = render("ribbons", "Ada", size=96, reveal=1.0)
    lit = [np.asarray(render("ribbons", "Ada", size=96, reveal=r,
                             ref=p["exposure_ref"])[0], float).sum()
           for r in (0.2, 0.6, 1.0)]
    assert lit[0] < lit[1] < lit[2]


def test_clip_frames_counts_and_sizes():
    frames = list(motion.clip_frames("ribbons", "Ada", size=64, fps=4,
                                     seconds=1, hold=0.5))
    assert len(frames) == 6 and frames[0].size == (64, 64)


def test_crossfade_length():
    red = [Image.new("RGB", (8, 8), "red")] * 10
    blue = [Image.new("RGB", (8, 8), "blue")] * 10
    out = list(motion.crossfade([iter(red), iter(blue)], fps=10, fade=0.3))
    assert len(out) == 17  # 20 frames, 3 overlap


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_encode_h264(tmp_path):
    path = tmp_path / "v.mp4"
    frames = (Image.new("RGB", (64, 64), (i * 20, 0, 0)) for i in range(8))
    assert motion.encode(frames, path, fps=8) == 8
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,pix_fmt",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    assert probe.stdout.strip() == "h264,yuv420p"


def test_vertical_layout_size():
    v = motion.vertical(Image.new("RGB", (300, 300)), "Quantum Mandala", "made from you")
    assert v.size == (1080, 1920)
