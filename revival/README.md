# Revival States

**Encode a photo as a quantum wavefunction. Watch it dissolve into
interference — then, at exactly one period, watch it come back.**

A photo's brightness map becomes the amplitude of a wavefunction,
expanded exactly in the eigenbasis of a 2D harmonic oscillator
(56 × 56 = 3,136 Hermite modes, computed by the stable three-term
recurrence). Because the oscillator's levels are equally spaced,
every phase re-aligns at t = 2π:

- **t = 0** — the encoded photo, textured by interference.
- **t = T/4** — the state collapses to a focused point of light with
  diffraction satellites (a fractional Fourier transform of the
  photo).
- **t = T/2** — the photo returns **point-reflected**: upside down.
  Measured overlap with the reflected original: 1.000.
- **t = T** — full **quantum revival**. Measured overlap: 1.000.

Two honest dead ends are worth recording: revival inside the photo's
*own* potential is weak (best measured overlap 0.132 — a generic
spectrum never re-phases), and grid propagation in a trap is wrecked
by FFT wraparound (0.041). The eigenbasis expansion is the method
that survives measurement.

## The stills are the product

Every instant of the evolution is a still. Six states of one portrait
are collected in `stills/` (RV-01…RV-06, registered in the
[Registry](../registry/)), each labelled by its phase. The standouts
are RV-01 (the encoded photo in ember interference) and RV-05 (the
inverted return). Sold as a series — encoding → dispersion →
inversion → revival — they tell the whole journey of a customer's
photo; the 15-second video (`revival.mp4`) is the teaser that sells
the story, and an optional add-on to a commission.

![Revival States — contact sheet](contact-sheet.png)

## Phase portraits (companion render)

Each still also ships with a **phase portrait**
(`stills/RV-0X-phase-portrait.png`): the *same* wavefunction ψ from
the same eigenbasis expansion, rendered with the domain-colouring
display rule in `pipeschrod_td.phase` — arg(ψ) → hue, |ψ| →
logarithmic brightness contours. The density stills discard the
phase; the portraits expose it: phase domains, and the nodal lines
(ψ = 0) between them. It is a portrait of our state, not a new
method — the mathematics is unchanged.

## Reproduce

```bash
uv run revival.py source.png revival.mp4     # the 15 s video
uv run revival_stills.py                     # the phase stills
```

*Part of [QRodinger](../README.md).*
