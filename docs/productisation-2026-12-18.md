# QRodinger — Productisation (Phase 5) 📦

> 📌 **Snapshot of 18 December 2026.** Paths, prices and decisions are as of that date; the [README](../README.md) and the [commercial plan](commercial-plan.md) describe the current state.

Date: 18 December 2026

---

## 📦 What a customer now receives

One command builds a complete, self-describing delivery folder:

```bash
python commissions.py PHOTO --slug jane-wedding --out orders/jane \
    [--products scattering,revival] [--size 1500] \
    [--vault --passphrase -]
```

```
orders/jane/
  scattering/   six variants (see below)
  revival/      six stills (validated engine) + six phase portraits
  vault/        <slug>.qrvault          (with --vault)
  traits.json   SHA-256 of every file, engine parameters,
                scattering fingerprint, Revival capture figure
  DELIVERY.md   contents, print guidance, the honest physics line
```

A sample delivery built from the owner's portrait sits outside the
repo (`sample-delivery/` on the dev VM): 19 files, Revival capture
0.932, and its scattering fingerprint `1e54a279…` matches the value
recorded for that portrait since the Vault first shipped — the
pipeline is consistent with everything already published.

---

## 🌊 The six scattering variants now exist as code

The product shape was documented (beams × palettes, buyer chooses)
and example images existed, but **no code in the repo could generate
the variants** — only the cross/natural configuration was
implemented. Phase 5 adds:

- `multi_packet_field` in PipeSchrod-TD (arbitrary packet sets;
  `scattering_field` is now exactly its cross special case —
  verified byte-identical output, as is the refactored renderer).
- The six variants in `scattering/scatter_art.py`: V1 cross/natural,
  V2 horizontal/natural, V3 diagonal/natural, V4 cross/gold,
  V5 vertical/neon, V6 horizontal/silver. Palettes are display
  grades on an identical physics field — the same honesty rule as
  the phase portraits, and stated as such in the code.

---

## 🔬 Revival deliveries use the validated engine

Stills come from the Phase 3 validated configuration (100 modes per
axis, capture reported per piece in `traits.json`), rendered with
the registered thermal palette (now `pipeschrod_td.phase.
thermal_density`). One defect was caught by the sample build: the
density resampler's Lanczos ringing produced slightly negative
values and NaN pixels in the palette; densities are now clipped at
zero (they are non-negative by definition) with a regression test.

---

## 🛠️ Tier mapping (existing prices, unchanged)

| Tier | Delivery |
|---|---|
| Digital [price removed] | Scattering variants (choose 1, keep all 6 files) |
| Framed [price removed] | + print of the chosen variant (print itself still arranged manually) |
| Full Journey [price removed] | + Revival stills & phase portraits + Vault included |
| Vault add-on [price removed] / Heirloom [price removed] | As decided 16 Dec; Heirloom certificate data = `traits.json` fingerprint + hashes |

Print guidance in DELIVERY.md is honest: 1500 px is crisp to
≈13 cm at 300 dpi (≈25 cm at 150 dpi); larger prints need a
high-resolution re-render, which `--size` supports at build time.

---

## 📋 Still manual / next phases

- Framing, printing, postage and payment are not automated here;
  ordering still runs through the Academy Page conversation.
- The Reveal video is not yet part of the builder (the portrait's
  existing `scattering/reveal.mp4` was made by the older scripts).
- The in-browser App still runs the legacy Revival mathematics and
  seals Vault containers at 310k iterations — Phase 6 (website)
  must align it with the validated engine and the Phase 4
  conditions before any public launch.
- Suite: **33 passed** (the commission smoke test makes it ~35 s).

---

*Part of the [QRödinger documentation](README.md) ⚛️ · All rights reserved*
