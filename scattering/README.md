# Scattering Art 🌊

**A Quantum Wave Scatters off Your Photo, and Its Current Draws the Art**

The photo becomes a potential terrain; wavepackets cross it; the
time-integrated probability current draws thousands of threads across the
frame. The source sets the terrain and the palette, then disappears: no viewer
can recognise the photo.

![Classics, Scattered — contact sheet](contact-sheet.png)

---

## 🔬 How It Works

1. **Terrain.** The photo's luminance is the potential V(x, y) on a 160 × 160 grid.
2. **Propagate.** Gaussian wavepackets (k = 0.55) cross it, propagated by a split-operator FFT solver for 760 steps with absorbing edges: a real time-dependent Schrödinger simulation.
3. **Current.** The time-integrated probability current j = Im(ψ*∇ψ) is a flow field bent by the photo's hills and valleys.
4. **Draw.** About 2,400 threads follow the current in the photo's own colours, over the scattering density. There is no photo underlay.

The parameters are part of each piece's definition (`traits.json`): the
thread pattern is a simulation at its stated resolution, not a
resolution-free continuum result.

---

## 🎨 Six Variants per Photo

Beam geometry changes the physics; palette changes only the display.

| Variant | Beams | Palette |
|------|---------|---------|
| V1 | cross | natural |
| V2 | horizontal | natural |
| V3 | diagonal | natural |
| V4 | cross | gold |
| V5 | vertical | neon |
| V6 | horizontal | silver |

![Portrait variants](variants-sheet.png)

The glowing evolution of this engine is the Luminous style
**Silk Current** (`qrodinger-art silk --photo …`).

---

## 🖼️ Classics, Scattered

| # | Scattered from | Character |
|------|---------|---------|
| SC-01 | Mona Lisa | golden-brown strata |
| SC-02 | The Starry Night | electric-blue silk river |
| SC-03 | The Great Wave off Kanagawa | white-silver waterfall threads |
| SC-04 | Girl with a Pearl Earring | luminous cascade on near-black |
| SC-05 | Water Lilies | yellow-green radiant burst |
| SC-06 | The Scream | copper-orange vertical flames |

The pieces are in [`pieces/`](pieces/), certified in the [Registry](../registry/).
A 15-second Reveal video is in [`reveal.mp4`](reveal.mp4).

---

## 🚀 Reproduce

```bash
uv run python -m qrodinger.art.scattering source.jpg piece.png         # one piece
uv run qrodinger-commission photo.jpg --slug jane --out orders/jane \
    --products scattering                                              # all six variants
```

---

*Part of [QRödinger](../README.md) ⚛️ · The original paintings are public domain; these scatterings are new works · All rights reserved*
