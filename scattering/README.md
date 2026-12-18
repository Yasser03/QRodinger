# Scattering Art

**A photo goes in. A quantum wave scatters off it. What comes out is
an abstract artwork the photo's owner could not have drawn — and no
viewer can recognise the photo from it.**

Scattering Art is QRodinger's generative-art engine, built after a
simple verdict on the earlier Eigenphoto styles: *a mask and a |ψ|²
tint is a filter, not art — the physics must generate the pixels.*
Two earlier attempts are documented in the project history for
honesty: spectral reconstruction ("Rebirth" — ghostly fragments) and
bound-state probability-current flow (physically too weak and local).
Scattering is the approach that worked.

## How it works

1. The source image becomes a **potential terrain**: its luminance
   map is the potential V(x, y) on a 160×160 grid.
2. Two **Gaussian wavepackets** (one horizontal, one vertical,
   k = 0.55) are propagated through that terrain with a
   split-operator FFT solver — a real time-dependent Schrödinger
   simulation, with absorbing boundaries.
3. The **time-integrated probability current** j = Im(ψ*∇ψ) is a
   frame-wide flow field, deflected by the photo's own hills and
   valleys.
4. ~2,400 threads follow the current, carrying the photo's local
   colours. The background is the scattering density itself, tinted
   by the same palette. **There is no photo underlay**: the source
   sets the terrain and the palette, then disappears.

Every parameter is recorded (`traits.json`), so any piece can be
reproduced and verified by re-running the simulation — and every
piece is certified in the [Registry](../registry/) (SC-01…SC-06).

## The product shape

A commission takes a customer's own photo (a wedding, a child, a
home, a place) and returns **six variants** — beam directions
(horizontal / vertical / diagonal / cross) × palettes (natural /
gold / neon / silver) — and **the buyer chooses**. The source photo
is deleted after scattering; only the artwork and its registry
fingerprint remain. A short "Reveal" video — the photo, the wave
crossing it, the threads drawing the artwork — accompanies each
commission.

## Classics, Scattered

The six public-domain Classics, re-scattered (pieces in `pieces/`):

| # | Scattered from | Character |
|---|---|---|
| S-01 | Mona Lisa | golden-brown strata |
| S-02 | The Starry Night | electric-blue silk river |
| S-03 | The Great Wave off Kanagawa | white-silver waterfall threads |
| S-04 | Girl with a Pearl Earring | luminous cascade on near-black |
| S-05 | Water Lilies | yellow-green radiant burst |
| S-06 | The Scream | copper-orange vertical flames |

![Classics, Scattered — contact sheet](contact-sheet.png)

## Portrait variants

Six variants scattered from one portrait (in `variants/`):
V1 cross/natural, V2 horizontal/natural, V3 diagonal/natural,
V4 cross/gold, V5 vertical/neon, V6 horizontal/silver.

![Portrait variants](variants-sheet.png)

The 15-second Reveal video for the portrait — photo, wavepackets
crossing, threads drawing the artwork — is in
[`reveal.mp4`](reveal.mp4).

## Reproduce

```bash
uv run python -m qrodinger.art.scattering source.jpg piece.png
```

*Part of [QRodinger](../README.md). The original paintings are
public domain; these scatterings are new works.*
