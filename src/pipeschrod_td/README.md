# PipeSchrod-TD ⏱️

**The Time-Dependent Companion to PipeSchrod**

[PipeSchrod](https://github.com/Yasser03/pipeschrod) solves 1D radial
bound-state problems. QRödinger's art also needs 2D wavepacket propagation
and a 2D oscillator eigenbasis; PipeSchrod-TD packages exactly those
solvers, plus a display rule for complex wavefunctions.

```python
from pipeschrod_td.scattering import scattering_field
from pipeschrod_td.revival import HarmonicRevival
from pipeschrod_td.phase import domain_color

ux, uy, mag, W = scattering_field(rgb)       # the probability-current field
engine = HarmonicRevival(luminance)          # validated defaults
print(engine.capture)                        # share of the image captured, e.g. 0.963
density = engine.density(0.5)                # the point-reflected return at T/2
portrait = domain_color(engine.state(0.25))  # phase as hue, |psi| as contours
```

---

## 📚 Modules

| Module | Physics | Powers |
|------|---------|---------|
| `pipeschrod_td.scattering` | Time-dependent Schrödinger equation in 2D (ħ = m = 1): Gaussian wavepackets propagated by split-operator FFT through a luminance potential, absorbing edges, time-integrated probability current j = Im(ψ*∇ψ). `multi_packet_field` takes any set of packets. | [Scattering Art](../../scattering/), Silk Current, the Vault fingerprint |
| `pipeschrod_td.revival` | Expansion in the 2D harmonic-oscillator eigenbasis (Hermite functions by the stable three-term recurrence); phases exp(−i(m+n)·2π·phase); point reflection at phase ½, revival at phase 1 | [Revival States](../../revival/) |
| `pipeschrod_td.phase` | No physics: display rules. `domain_color` (arg ψ → hue, \|ψ\| → logarithmic contours) and `thermal_density` (the Revival palette) | Phase portraits, Revival stills |

---

## 🔬 Validated Configuration

Measured in the [validation report](../../docs/validation-2026-12-18.md):

| Check | Result |
|------|---------|
| Free Gaussian packet vs analytic spreading | 0.0% difference; norm kept to 1 × 10⁻⁶ |
| Revival Gram deviation (100 modes, extent 14.2, grid 1024) | 0.009 |
| Revival norm drift over a full period | ≤ 7 × 10⁻⁴ |
| Revival capture on a detailed test image | 0.963 |

The evolution is exact within the 100 × 100-mode subspace, up to those
residuals; `engine.capture` reports the share of each image the subspace
holds.

`HarmonicRevival.legacy(...)` reproduces the configuration the registered
RV-01…RV-06 pieces were rendered with (56 modes, extent 3.4). It is kept only
for reproducibility: it is measurably not exact (Gram deviation 0.93), and
its "1.000" fidelities held by symmetry, not accuracy. New work uses the
defaults.

---

## 🧪 Tests

`tests/test_scientific_validation.py` pins every number above, including the
legacy flaws, so neither engine can drift silently.

---

*Part of [QRödinger](../../README.md) ⚛️ · Author: Dr. Yasser Mustafa · All rights reserved*
