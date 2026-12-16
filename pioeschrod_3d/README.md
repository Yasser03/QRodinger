# PioeSchrod-3D

**The time-dependent companion to [PipeSchrod](https://pypi.org/project/pipeschrod/).**
PipeSchrod solves 1D radial bound-state problems; the QRodinger art
engines need two things it never had — 2D wavepacket propagation and
a 2D oscillator eigenbasis. PioeSchrod-3D packages exactly those two
solvers, so the whole product line now runs on the PipeSchrod family:

| Module | Physics | Powers |
|---|---|---|
| `pioeschrod_3d.scattering` | Time-dependent Schrödinger equation in 2D (ħ = m = 1): Gaussian wavepackets, split-operator FFT propagation through a luminance potential, absorbing boundaries, time-integrated probability current j = Im(ψ*∇ψ) | [Scattering Art](../scattering/) |
| `pioeschrod_3d.revival` | Exact expansion in the 2D harmonic-oscillator eigenbasis (Hermite functions by the stable three-term recurrence); phases exp(−i(m+n)·2π·phase); revival at phase 1, point reflection at phase ½ | [Revival States](../revival/) |

```python
from pioeschrod_3d.scattering import scattering_field
from pioeschrod_3d.revival import HarmonicRevival

ux, uy, mag, W = scattering_field(rgb_array)      # the thread field
revival = HarmonicRevival(luminance, modes=56)
density = revival.density(0.5)                    # the inverted return
print(revival.fidelity(1.0))                      # 1.000
```

## Verification — outputs unchanged

The art engines were refactored onto this package on 16 Dec 2026 and
their outputs re-rendered and compared **byte-for-byte** (SHA-256)
against the published pieces:

- `scatter-01-mona-lisa.png` — identical (`45468278…`)
- portrait scattering piece (V1 source) — identical (`cf7e0a98…`)
- Revival stills RV-01…RV-06 — all identical (RV-05: `cea94d0d…`)
- Revival fidelities after refactor: t=π reflected **1.000**, t=2π
  revival **1.000**

*Author: Dr. Yasser Mustafa. Version 0.1.0.*
