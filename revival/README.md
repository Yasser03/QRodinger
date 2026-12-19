# Revival States 🔄

**A Photo as a Wavefunction: It Dissolves, Returns Inverted, and Revives**

A photo's brightness becomes the amplitude of a wavefunction, expanded in the
eigenbasis of a 2D harmonic oscillator. Because the oscillator's levels are
equally spaced, every phase realigns after one period: the photo dissolves
into interference, returns point-reflected at half the period, and revives at
the full period.

![Revival States — contact sheet](contact-sheet.png)

---

## 🌟 The Journey

| Phase | What you see |
|------|---------|
| **t = 0** | the encoded photo, textured by interference |
| **t = T/4** | the state focuses to a point of light with diffraction satellites (a fractional Fourier transform) |
| **t = T/2** | the photo returns **upside down** (point-reflected) |
| **t = T** | full **quantum revival** |

Each still also has a **phase portrait**: the same ψ rendered by
`pipeschrod_td.phase.domain_color` (arg ψ as hue, |ψ| as logarithmic
contours), showing the phase domains and nodal lines the density discards.
It is a display rule; the mathematics is unchanged.

---

## 🔬 Honest Numbers

- **Registered pieces RV-01…RV-06** were rendered with the legacy
  configuration (56 × 56 modes, extent 3.4). They are what they always were
  as images, but that configuration is not an exact oscillator evolution:
  its often-quoted fidelities of 1.000 held by symmetry, not accuracy. See
  the [validation report](../docs/validation-2026-12-18.md).
- **New pieces** use the validated engine: 100 × 100 modes, Gram deviation
  0.009, norm drift ≤ 7 × 10⁻⁴, and a measured capture (96% on a detailed
  test image) recorded in each piece's traits.
- Two dead ends are recorded for honesty: revival inside the photo's own
  potential is weak (best overlap 0.132), and grid propagation in a trap is
  spoiled by FFT wraparound (0.041).

---

## 🚀 Reproduce

```bash
# the registered stills and phase portraits (legacy configuration)
uv run python revival/revival_stills.py source.png revival/stills
uv run python revival/phase_portraits.py source.png revival/stills

# the 15-second video
uv run python revival/revival.py source.png revival.mp4

# new commissions use the validated engine
uv run qrodinger-commission photo.jpg --slug jane --out orders/jane --products revival
```

---

*Part of [QRödinger](../README.md) ⚛️ · Engine: [PipeSchrod-TD](../src/pipeschrod_td/) · All rights reserved*
