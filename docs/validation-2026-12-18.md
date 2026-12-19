# QRodinger — Scientific Validation Report (Phase 3) 🔬

> 📌 **Snapshot of 18 December 2026.** Paths, prices and decisions are as of that date; the [README](../README.md) and the [commercial plan](commercial-plan.md) describe the current state.

Date: 18 December 2026
Environment: clean Python 3.12 virtual environment on the development
VM (Linux). These tests were **not** run on the owner's Windows
machine. Test image for the Revival measurements: *The Starry Night*
(the Classics set's own piece image, 128×128 luminance) — chosen
because it is highly detailed; smoother portraits capture better.

---

## 🔄 1. Revival States engine — the legacy configuration is not exact

The published RV-01..06 pieces were rendered with `N = photo size`,
`M = 56` modes per axis and extent 3.4. Measured:

| Quantity | Legacy (M=56, extent 3.4) | Requirement |
|---|---|---|
| Gram deviation from identity | **0.928** | ≈ 0 |
| cond(Gram) | **9.6 × 10¹⁶** (numerically singular) | moderate |
| t = 0 representation error ‖state(0) − ψ₀‖/‖ψ₀‖ | **0.581** | ≈ 0 |
| ‖state(0)‖² | **1.564** (ψ₀ has norm 1) | 1 |
| ‖state‖² across phases | 1.01 – 1.56 | constant (unitary) |

Root cause: Hermite mode *n* has its turning point at √(2n+1); at
extent 3.4 every mode above *n* ≈ 5 is truncated, and the truncated
high modes are nearly linearly dependent on the small interval, so
the "orthonormal basis" is neither complete nor orthogonal there.
The often-quoted fidelities of 1.000 at T/2 and T held **by parity
and projection symmetry, not by accuracy**: `fidelity()` compared the
evolved state with the engine's own distorted `state(0)`, never with
the photo. A Gram-corrected (dual-basis) repair was tested and
rejected: with cond(G) ≈ 10¹⁷ it explodes (representation error
≈ 10⁶).

**What this means for the published pieces:** they are exactly what
they always were as images, and they remain byte-for-byte
reproducible (`HarmonicRevival.legacy`). What was wrong is the
*claim*: their evolution is a deterministic interference pattern
dominated by the low modes — visually a dispersing/reviving photo —
but it is not a quantitatively exact oscillator evolution of the
photo. Customer text must not call the legacy pieces "exact".

---

## 🔬 2. The validated configuration

Defaults are now `M = 100` modes per axis, extent = √(2M+1) + 0.5
(14.2 at M=100), internal grid 1024. Measured at M=100 / extent 14.2
/ grid 1024 on the test image:

| Quantity | Validated |
|---|---|
| Gram deviation | **0.009** |
| Norm drift over a full period | **≤ 7 × 10⁻⁴** |
| Spectral capture ‖state(0)‖² | **0.963** |
| Honest fidelity at T (vs the photo itself) | 0.963 (= capture) |
| Honest fidelity at T/2 (vs the reflected photo) | ≈ capture |

The evolution is the exact evolution of the photo's **projection**
onto the 100×100-mode subspace, up to the residuals above. The
remaining 3.7% is the photo's finest detail, which no finite Hermite
subspace captures; `engine.capture` reports the figure per image so
every future piece can carry it as a trait. Smaller/cheaper settings
were measured too (M=56/extent 10.6/grid 768: capture 0.951, Gram
0.013; M=144: capture 0.973) — the defaults sit at the knee of the
cost/accuracy curve.

Art drift: densities from the validated engine correlate 0.67–0.87
with the legacy engine at intermediate phases on the test image.
New Revival pieces will look like siblings of RV-01..06, not twins;
the registered pieces are not regenerated.

---

## 🌊 3. Scattering engine — scheme exact, pattern resolution-defined

- **Free-space check (analytic):** a Gaussian packet propagated with
  the production scheme (V = 0, absorber off) matches the closed-form
  spreading law s²(t) = σ²/2 + t²/(2σ²) to **0.0%** (84.86 vs 84.86),
  centre of mass exact, norm conserved to 1 × 10⁻⁶. The
  split-operator FFT scheme is implemented correctly.
- **Absorber:** in the production configuration 71.5% of the
  packet's probability survives 760 steps; 28.5% is absorbed at the
  edges, by design. This is a property of the artwork, now measured.
- **Resolution sensitivity:** comparing the *same physical setup*
  discretised at N=80 and N=160, the current-magnitude and density
  fields correlate only ≈ 0.54. Long interference trains in a
  terrain are chaotically sensitive to discretisation. Conclusion:
  a Scattering piece is a simulation **at its stated resolution and
  parameters** (N=160, σ=13, k=0.55, 760 steps, dt=0.055) — those
  parameters are part of the piece's fingerprint. Do not claim a
  resolution-independent continuum result.
- **Bug found and fixed:** `scattering_field` crashed for any input
  image not already N×N (the potential kept the photo's size while
  the propagation used N). It now resamples internally; output on
  the production path is byte-identical (field hash unchanged).

---

## ⚖️ 4. Claim guidance (binding for customer-facing text)

Allowed, because measured:

- "Simulated with a split-operator solver for the time-dependent
  Schrödinger equation; the free-packet spreading matches the
  analytic solution."
- "Revival pieces (validated engine): the photo's projection onto
  10,000 harmonic-oscillator modes, evolved exactly within that
  subspace; 96%+ of the image's norm is captured (per-piece figure
  in its traits)."
- "At half the period the state is the point-reflected image; at
  the full period it revives — up to the measured capture."

Not allowed:

- "Exact quantum evolution of your photo" (any engine).
- "Quantum-generated" in any sense implying quantum hardware or
  quantum advantage. These are classical simulations of quantum
  equations.
- Fidelity "1.000" figures from the legacy engine.

---

## 🧪 5. Regression tests

`tests/test_scientific_validation.py` pins every number above:
validated Gram/capture/drift bands, the legacy flaws (so legacy
cannot silently change and break reproducibility of RV-01..06), the
analytic free-packet law, and the `scattering_field` size fix.
Full suite: **23 passed, 11 subtests**.

---

## 📋 6. Known follow-ups

- The in-browser QRodinger App still implements the legacy Revival
  mathematics in JavaScript; align it with the validated engine (or
  label it) before any public launch.
- `vault.py` reports a wrong passphrase as a raw
  `cryptography.exceptions.InvalidTag` traceback; Phase 4 should
  turn it into a clean error.

---

*Part of the [QRödinger documentation](README.md) ⚛️ · All rights reserved*
