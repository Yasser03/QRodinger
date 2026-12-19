# Classics, Solved 🖼️

**Famous Paintings, Solved as Quantum Systems and Repainted by Their Own Wavefunctions**

Six public-domain masterpieces, each treated as a quantum system in its own
right. The painting's statistics (brightness, contrast, dynamic range, edge
density, colourfulness, smoothness) choose one of PipeSchrod's five potentials
and scale its parameters; PipeSchrod solves it; and **Style B (RGB
superposition)** repaints the work, modulating red, green and blue by |ψ|² of
bound states 0, 1 and 2.

![Classics, Solved — contact sheet](contact-sheet.png)

---

## 📊 The Six Systems

| # | Work | Family | Bound states | E1–E5 (GeV) |
|------|---------|---------|---------|---------|
| 01 | Mona Lisa, Leonardo da Vinci | Woods–Saxon (V0 = 0.73) | 14 | 3.2629, 3.6639, 3.8256, 3.8918, 3.9915 |
| 02 | The Starry Night, Vincent van Gogh | Morse (De = 1.5) | 15 | 4.0102, 4.5814, 4.9564, 5.1355, 5.1924 |
| 03 | The Great Wave off Kanagawa, Hokusai | Morse (De = 1.5) | 15 | 6.1985, 6.7011, 7.0683, 7.2991, 7.3969 |
| 04 | Girl with a Pearl Earring, Vermeer | Woods–Saxon (V0 = 0.802) | 14 | 2.7328, 3.1826, 3.3473, 3.4248, 3.5408 |
| 05 | Water Lilies, Claude Monet | Harmonic (ω = 0.251) | **4** | 6.1060, 6.9970, 7.8880, 8.7790 |
| 06 | The Scream, Edvard Munch | Coulomb (Z = 2) | 14 | 5.3698, 5.3967, 5.4421, 5.5057, 5.5877 |

Rarity comes from the physics: **Water Lilies** is the only harmonic piece,
with just four bound states (no E5), and **The Scream** is the only Coulomb
piece, with the tightest, Rydberg-like spectrum.

Full traits (scores, runner-up family, source hashes) are in
[`traits.md`](traits.md), [`traits.csv`](traits.csv) and
[`traits.json`](traits.json); the pieces are in [`pieces/`](pieces/).

---

## 🛡️ Portrait Protection (v4)

Style B's radial field blooms at the image centre, which on a person means a
rainbow target on the chest and shifted skin tones. Pieces 01 and 04 use the
v4 painter (`build_v4_protected.py`): inside a feathered skin and subject
mask all channels share one ground-state multiplier, so brightness breathes
but hue cannot shift. Measured skin hue shift: Mona Lisa 22.3° → 2.3°, Girl
with a Pearl Earring 35.2° → 4.7°. The physics (family, parameters,
spectrum) is unchanged.

---

## 🚀 Reproduce

```bash
# place the six source reproductions in classics/sources/
# (names and hashes are recorded in traits.json), then:
cd classics
uv run python build_classics.py
uv run python build_v4_protected.py     # pieces 01 and 04
```

The spectra reproduce exactly. Pixels can differ slightly with other Pillow
versions; the registered PNGs are the canonical pieces.

---

*Part of [QRödinger](../README.md) ⚛️ · The paintings are public domain; these transformations are new works · All rights reserved*
