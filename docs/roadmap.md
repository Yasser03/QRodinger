# QRödinger Roadmap 🧭

**What the Engine Does, What Was Audited, and What Comes Next**

The technical plan for QRödinger: the engines and what they compute, the
audit findings (fixed and open), the enhancements ranked by the value they
add, and how the work is protected. Service pricing is not part of the public
repository; customer prices are on the website.

---

## 📚 What the Code Does

| Engine | Input | Mathematics | Output | Where |
|---|---|---|---|---|
| Quantum QR | vCard or any text | SHA-256 → Cornell potential (α, b, m) → radial Schrödinger equation, FGH method, 200-point grid (PipeSchrod) → \|ψₙ(r)\|² | QR code whose data modules shrink with \|ψ\|² by radius; verified decode; E1–E5 "fingerprint" | `src/qrodinger/` |
| Scattering Art | Photo | Luminance → V(x,y); Gaussian wavepackets propagated by split-operator FFT, 760 steps on 160²; time-integrated probability current | ~2,400 streamline threads; six variants (3 beam geometries × palettes) | `src/pipeschrod_td/scattering.py`, `src/qrodinger/art/` |
| Revival States | Photo | Projection onto 100×100 Hermite modes; phases e^{-i(m+n)t}; point reflection at T/2, revival at T | Six stills plus domain-colour phase portraits; capture figure | `src/pipeschrod_td/revival.py` |
| Classics, Solved | Painting | Image statistics → potential family (Cornell, Morse, Woods-Saxon, harmonic, Coulomb) → three bound states modulate R/G/B | Repainted image | `classics/` |
| Vault | Photo + passphrase | AES-256-GCM, PBKDF2 (600k), scattering fingerprint as salt/AAD | `.qrvault` container | `src/qrodinger/vault.py` |
| Book | Text | zlib → Base45 → chunked QR codes, each painted | Multi-code book with exact round trip | `book/` |
| Registry | Records | Lookup by energies or 12-hex fingerprint | Static verify page | `registry/` |

The Phase 3 validation is sound and I rely on it: the scattering scheme
matches the analytic free-packet law; the validated Revival engine has a
Gram deviation of 0.009 and 96% capture on a detailed image; the legacy
Revival configuration (which rendered the registered RV pieces) is
measurably not exact and must not be described as such.

---

## 🔍 Audit: Findings and What Was Done

### Fixed in this commit

| # | Finding | Impact | Fix |
|---|---|---|---|
| A1 | `commissions.py` imported the scattering fingerprint from `vault.py`, which imports `cryptography` at load. A plain `uv sync` (no `vault` extra) crashed the core product. | High: the main deliverable failed on a clean install | Fingerprint moved to `qrodinger.fingerprint`; regression test simulates a missing `cryptography` |
| A2 | CI installed `pip install .` without the vault extra, so `tests/test_vault_security.py` could not import | CI could not be green | CI installs `.[vault]`, adds ruff lint and console-script smoke tests |
| A3 | Four copies of the OpenCV decoder, two of Base45, a copy of the module renderer (pilot), three spellings of the PipeSchrod pipeline, three copies of the Revival thermal palette, plus `archive/` duplicates | Bugs fixed in one copy stay in the others | One implementation each (`decode.py`, `codec.py`, `render.py`, `spectrum.solve_radial`, `pipeschrod_td.phase.thermal_density`); `archive/` removed (still in git history) |
| A4 | Single 550-line module, `sys.path` hacks in every script, root-level scripts | Hard to package, test or sell as an API | `src/` layout, three console scripts, no path hacks except the documented `vault/vault.py` wrapper |
| A5 | Registry README said 23 records; there are 35 | Inconsistent trust material | Updated |

**Behaviour was verified unchanged.** Before and after the restructure I
hashed: `generate` at states 0 and 2, with a photo halftone and with an
embedded photo; Revival densities (legacy and validated); the scattering
fingerprint; a full commission build (all 12+ files); all 12 pilot pieces;
all 5 Book codes. Every hash is byte-identical. Suite: 36 tests pass (33
before plus 3 new).

### Found, not changed (decisions or larger work)

| # | Finding | Why it matters | Recommendation |
|---|---|---|---|
| F1 | **Registered pieces do not reproduce byte-for-byte in today's locked environment.** Physics reproduces exactly (every energy matches). Pixels do not: Pillow 13 rasterises fractional-pixel rectangles differently (about 1.9% of pixels on ES-002), and the newer OpenCV now decodes ES-001, ES-005 and ES-009 at 100% modulation where they were registered at 40%. | "Anyone can re-run and get the same image" is not true across library versions. The *fingerprints* stay valid. | Keep the registered PNGs as the canonical artefacts. Record library versions in `traits.json`. For a v2 renderer, snap module squares to whole pixels and make the depth ladder a recorded input rather than a decoder outcome. That changes output, so ship it as a new renderer version, never as a silent fix. |
| F2 | **The "physics checksum" is not anti-forgery.** The README said a forged card "produces the wrong spectrum, and re-solving exposes it". A forger re-solves too. The energies only show that printed numbers match the payload. | Overclaiming authenticity is a legal and reputational risk if sold to businesses. | README wording corrected in this commit. If authenticity is to be sold, add signatures (E2). |
| F3 | **Registry verification is a lookup.** Pasting a registered piece's public energies returns "Genuine" for any image. | Same as F2 | The site now says "matches its record; not a tamper-proof seal". Fix with E2. |
| F4 | **Decoder robustness was only measured with OpenCV.** I tested every registered QR piece with ZXing (the engine behind many Android scanners): all pass at full size and when downscaled to 360 px, except the very dense Book codes at 360 px. jsQR (a popular browser decoder) fails on every styled piece but reads plain codes. | Business buyers will scan with many apps | Add ZXing as a second gate before delivery (E3). The website's Verify page uses ZXing (WebAssembly) for this reason. |
| F5 | About 60 MB of PNG and MP4 in git, all full resolution, publicly downloadable | IP leakage, slow clones | See "Protecting the IP" |
| F6 | No `LICENSE` file; README said "MIT licence" with no scope, so it arguably covered the artworks too | Anyone could print and sell the registered art | Resolved 18 Dec 2026: all rights reserved (`LICENSE`) |
| F7 | Commit history has runs of identical messages ("Phase 2: …" ×9), made one file per commit | Cosmetic | Squash-merge future work |
| F8 | `classics/build_v4_protected.py` and the classics builder still carry their own painters, and their source images are not in the repo, so they cannot be re-run or tested | Untestable code in a sold collection | Add the public-domain sources, or mark the folder as frozen |
| F9 | `revival/revival.py` (the video) still uses the legacy engine and is not part of `qrodinger-commission` | Superseded: `qrodinger-video` now renders loops and reveals with the validated engines | Done |

### Folder structure (now)

```
src/qrodinger/        library + CLIs (vcard, spectrum, render, decode,
                      generate, cli, codec, fingerprint, vault,
                      commissions, art/luminous, art/motion,
                      art/scattering)
src/pipeschrod_td/    time-dependent engines
tests/                56 tests
pilot/ classics/ scattering/ revival/ book/   registered collections
registry/ vault/ service/ examples/ docs/
website/              sales site (static)
```

The collection folders stay at the top level on purpose: all 35 registry
records and any printed certificates link to `tree/main/<collection>`.
Moving them would break provenance links that customers hold.

---

## 🚀 Enhancements, Ranked by Value

Each item makes the work more valuable to clients or cheaper to deliver.
Effort is for one developer who knows the repository.

| Rank | Enhancement | Value | Effort |
|------|---------|---------|---------|
| E1 | **Brand colour, SVG and CSV batch** (`--colour`, `--svg`, `--batch` with `manifest.csv`) | Team cards and print-shop delivery; printers need vectors | ✅ Done |
| E2 | **Signed certificates.** An Ed25519 key signs each registry record (payload hash, energies, file hashes); the verify page checks the signature | Turns "matches a record" into "issued by QRödinger" | 2–3 days |
| E3 | **Second decoder gate.** OpenCV *and* ZXing must pass before a file is saved | Scan reliability backed by evidence | 0.5 day |
| E4 | **Logo or monogram in the centre** of business codes, paid from the error-correction budget and verified | The most requested feature in branded QR | 1–2 days |
| E5 | **Event station.** A small app wrapping `generate` with a kiosk form, a big-screen view and an email-the-files step | Live events | 3–5 days |
| E6 | **Videos in the delivery builder** | Loops and reveals rendered automatically | ✅ Done (`qrodinger-video`) |
| E7 | **Reproducibility hardening**: library versions in `traits.json`, a physics-level golden test in CI, a renderer v2 with pixel snapping | Protects the registry's credibility as volume grows | 1–2 days |
| E8 | **Vectorise thread drawing** in `art/scattering.py`, checked against golden hashes | Faster deliveries | 1 day |
| E9 | **Vault QRV2** (Argon2id, whole header authenticated), as the security review recommends | Needed if the Vault becomes a headline feature | 2 days |
| E10 | **Public API** (`POST /qr` → verified PNG, SVG and fingerprint) | A developer and agency channel, once demand is proven | 3–5 days |
| E11 | **Photo-as-potential V(r)** for portrait QR codes | A new art family | Research spike |

The package is proprietary (`Private :: Do Not Upload` classifier, so PyPI
rejects an accidental upload). Commercial glue (order backend, event station,
palettes for paid series) belongs in a private repository.

---

## 🎨 The Luminous Upgrade (19 Dec 2026)

The original Scattering and Revival renders were judged unlikely to attract
clients. `qrodinger.art.luminous` adds eight styles rendered as additive
light: Wavefront Portrait (a recognisable likeness drawn by a matter wave's
wavefronts), Quantum Mandala, Light Trails, Silk Current, Resonance,
Quasicrystal, Orbital Nebula and Wave Ribbons. Six need only words, which
opens gifts for weddings, births and anniversaries without a photo upload.
`qrodinger.art.motion` adds perfect loops (Mandala, Quasicrystal), reveals
(Light Trails, Wavefront Portrait, Wave Ribbons) and captioned vertical reels.

Honesty rules carried over: each style is a real solution or simulation of
Schrödinger's equation; colours are display choices; in the Wavefront
Portrait the line *geometry* is computed and the line *brightness* follows
the photo, which the website states.

---

## 🛡️ Protecting the Work

What is protectable is not the equations (public science) or the visible
code. It is **the name, the registered pieces, the curated parameters and
palettes, the delivery pipeline and the registry's authority.**

1. **Licence (decided 18 Dec 2026).** The whole repository, code and artworks, is all rights reserved (`LICENSE`).
2. **Move print-quality files out of the public repository.** Replace the full-resolution PNGs and MP4s with previews and keep originals private. They remain in git history, so the cleanest option is a new public engine repository with this one made private.
3. **Trademark "QRödinger"** before spending on advertising.
4. **Signed certificates (E2).** Visible code can be copied in breach of the licence; only the private signing key makes a registered piece.
5. **Keep the commercial layer private:** order backend, event station, paid-series palettes, customer data.
6. **On the website:** only 640 px watermarked previews and 720 px videos are published.

---

## 📈 Next

| Order | Work |
|------|---------|
| 1 | E3 second decoder gate |
| 2 | E2 signed certificates |
| 3 | E5 event station |
| 4 | E7 reproducibility hardening |
| 5 | Move print-quality files out of the public repository |

---

*Part of the [QRödinger documentation](README.md) ⚛️ · All rights reserved*
