# QRödinger

**A QR code painted by a wavefunction.**

QRödinger generates a business-card QR code whose *styling* comes from
solving the Schrödinger equation. The payload is an ordinary, standard
vCard — any phone camera reads it. But no two QRödinger codes look alike:
each one ripples with the probability density of a quantum system derived
from its own contents. By default the painter is the **2nd excited bound
state**, whose two radial nodes carve a bold ring into the code — and which
also proved the most robust of all states in stress tests (downscaling,
rotation, blur, JPEG damage: 11/12 passed, level with a plain QR). Other
states, including the ground state, are one flag away (`--state`).

![The QRödinger ecosystem](docs/images/ecosystem.png)

*The QRödinger ecosystem: a vCard becomes a Cornell potential, PipeSchrod
solves it, |ψ|² paints the QR modules, and OpenCV verifies the result
against its eigenvalue fingerprint — the same pipeline behind the
Eigenstate collection below.*

![Sample QRödinger business-card QR code](examples/sample_business_card_qr.png)

*Sample: Yasser Mustafa's business card, painted by the 2nd excited state
(the default). Quantum fingerprint (bound-state energies of its derived
Cornell system, GeV): E1 = 3.7944, E2 = 4.5636, E3 = 5.0491, E4 = 5.4462,
E5 = 5.7963. Verified: OpenCV decodes this image back to the exact vCard,
at 100% modulation depth.*

## The art: Luminous (eight styles)

`qrodinger-art` renders solutions of Schrödinger's equation as light. A name,
a date, a message or a photo sets the quantum numbers, so every piece is
unique and deterministic, and its parameters are returned for the registry.

| Style | Physics |
|---|---|
| Wavefront Portrait | A matter wave propagated through the photo (paraxial Schrödinger equation); its wavefronts are the lines |
| Quantum Mandala | 2D oscillator eigenstates whose angular momenta share a factor k: exact k-fold symmetry |
| Light Trails | de Broglie–Bohm trajectories of colliding wavepackets around a well |
| Silk Current | The Scattering probability current over a photo, as glowing streamlines |
| Resonance | Degenerate eigenmodes of a square quantum billiard |
| Quasicrystal | A free-particle eigenstate of n equal-energy plane waves |
| Orbital Nebula | Hydrogen superpositions sampled as a cloud of stars |
| Wave Ribbons | A 1D wavepacket's Re ψ and Im ψ through time, in perspective |

```bash
uv run qrodinger-art mandala --seed "Jane & Omar, 12 June 2027" --out art/
uv run qrodinger-art wavefront --photo portrait.jpg --palette neon --out art/
uv run qrodinger-art all --photo portrait.jpg --out art/      # every style
uv run qrodinger-commission photo.jpg --slug jane --out orders/jane \
    --products luminous --styles wavefront,mandala --variations 4
```

**Videos** (`qrodinger-video`, H.264 MP4 for social media). Each frame is the
physics at a later moment: the Mandala evolves through one full period (a
perfect loop, since its energies are integers), the Quasicrystal's phase
flows over its still density (a perfect loop), and Light Trails, Wavefront
Portrait and Wave Ribbons are revealed as the simulation runs.

```bash
uv run qrodinger-video mandala --seed "Baby Leo, 3 March" --out mandala.mp4
uv run qrodinger-video wavefront --photo portrait.jpg --palette neon --out portrait.mp4
uv run qrodinger-video trails --seed "Acme Labs" --vertical --out reel.mp4  # 1080x1920
```

## The art: Scattering & Revival

QRodinger has grown a second life as **generative art**, after an
honest verdict on its earlier photo styles: *a mask and a |psi|^2 tint
is a filter, not art - the physics must generate the pixels.* Two
engines survived measurement:

- **[Scattering Art](scattering/)** - two wavepackets cross the photo
  as a potential terrain; the time-integrated probability current
  draws ~2,400 colour threads across the whole frame. The source sets
  the terrain and the palette, then disappears: no viewer can
  recognise it. Six variants per photo (beam direction x palette);
  the buyer chooses. Includes the *Classics, Scattered* set (SC-01..06)
  and a 15-second Reveal video.
- **[Revival States](revival/)** - the photo encoded as a wavefunction
  in an exact harmonic-oscillator eigenbasis (3,136 modes). It
  dissolves into interference, returns point-reflected at half period
  and revives at the full period (measured overlaps 1.000). Six
  phase-labelled stills per photo (RV-01..06) plus a 15-second
  Revival video. Each still also has a **phase portrait**
  (`pipeschrod_td.phase`): the same wavefunction under a
  domain-colouring display rule — arg(ψ) as hue, |ψ| as logarithmic
  brightness contours — exposing the phase domains and nodal lines
  the density stills discard. A display rule only; the mathematics
  is unchanged.

Every piece is certified in the **[Registry](registry/)** (35
records). The stills are the product; the videos are the teasers.

**The service** ([service/](service/)): send a photo, receive six
scattering variants and six revival states to choose from - [price removed]
digital / [price removed] framed, **free during the launch trial**, pay after
preview when paid service starts. Your photo is deleted after
scattering; only the artwork and its registry fingerprint remain. A
browser studio app runs the same engines entirely on the visitor's
device, so a photo never leaves their phone or laptop.

## How it works

1. **The payload stays standard.** Card fields become a vCard 3.0 string,
   encoded as a QR code with error-correction **level H** (~30% of modules
   can be damaged and the code still scans). That tolerance is the budget
   that pays for the art.
2. **The data becomes a quantum system.** The vCard text is hashed with
   SHA-256, and hash bytes deterministically set a Cornell potential
   (α ∈ [0.30, 0.70], b ∈ [0.10, 0.25], m₁ = m₂ ∈ [1.0, 5.0]). Change one
   letter of the card and you get a different physical system.
3. **Solve.** [PipeSchrod](https://pypi.org/project/pipeschrod/) solves the
   1D radial Schrödinger equation for that potential
   (`PipeSchrod >> Cornell >> Grid(N=200, rmax=20) >> Solve("FGH")`),
   yielding the bound-state spectrum and wavefunctions ψ(r).
   The first energies are the card's **quantum fingerprint**.
4. **|ψ|² paints the modules.** Each dark module (outside the protected
   finder/timing patterns) is drawn at a size scaled by |ψ(r)|² sampled at
   the module's radial distance from the QR centre — modules swell where
   the probability density peaks and shrink where it fades. The default
   painter is the 2nd excited state (ψ with two radial nodes, hence the
   ring); pick another with `--state 0` (ground), `--state 1`, `--state 3`,
   and so on.
5. **Optional photo.** A photo can be blended into the centre as a
   greyscale halftone underlay, paid for from the same error-correction
   budget.
6. **Always verify.** Every render is decoded back with OpenCV and compared
   to the exact vCard. If it fails, modulation depth is reduced in steps
   (100% → 80% → … → plain QR) until it scans. The tool prints the depth
   at which verification passed.

**Verification idea:** because the spectrum is a deterministic function of
the card data, the printed energies act as a physics-derived checksum:
editing the payload (a phone number, say) while keeping the printed
energies is exposed by re-solving. It is a consistency check, not a
seal: the function is public, so anyone can regenerate matching energies
for an edited card. Proving *who issued* a piece needs a signature (see
`docs/commercial-plan.md`, E2).

## Two photo modes

A photo can be included in two very different ways:

- **Halftone decoration (default, `--photo`).** The picture is blended
  into the centre of the QR *image* as a greyscale halftone. It is purely
  visual: the payload is unchanged (level H, small QR), and when someone
  scans the code the saved contact has **no picture**.
- **Embedded photo (`--embed-photo`).** The picture is shrunk, re-encoded
  as a small JPEG, base64-encoded and stored inside the vCard itself as a
  standard `PHOTO;ENCODING=b;TYPE=JPEG:` property (folded at 75 octets
  per RFC 2425). Scan the code and the contact is saved **with** the
  photo.

The embedded mode pays for the picture with capacity: a QR code holds at
most ~2.9 KB of bytes (version 40, level L) and base64 inflates the JPEG
by a third, so QRödinger tries a ladder of photo sizes/qualities
(96×96 q50 → 32×32 q20), drops error correction to **M**, then **L**,
and reduces the |ψ|² modulation, until OpenCV decodes the render back to
the exact vCard. The sample below passed at the first rung: photo
96×96, JPEG quality 50 (1,893 bytes → 2,524 base64 chars), total payload
2,868 bytes, QR **version 40**, error correction **L**, modulation 60%.

![Sample QRödinger QR code with embedded photo](examples/sample_business_card_qr_photo.png)

*Sample with embedded photo: same card as above, but the saved contact
now includes Yasser's photo.*

**Contact-app caveat:** the PHOTO field is standard vCard 3.0 and
Android's contacts generally display it, but some apps — notably iOS
Contacts — may silently ignore embedded vCard photos even when they are
present and valid. That is an app limitation, not a data problem: the
bytes are verifiably inside the code.

## Install

This project uses [uv](https://docs.astral.sh/uv/) for dependency
management (dependencies live in `pyproject.toml`, pinned in `uv.lock`):

```bash
uv sync                 # core: QR codes, Scattering, Revival, commissions
uv sync --extra vault   # + the Vault (AES-256-GCM, needs cryptography)
```

This installs three commands: `qrodinger` (QR codes), `qrodinger-commission`
(customer deliveries) and `qrodinger-vault` (seal/open photo vaults).

## Usage

Contact fields default to empty so the CLI never embeds personal data
without being asked. Supply the fields you want included in the vCard.

```bash
# Create a contact QR — painted by the 2nd excited state
uv run qrodinger --name "Jane Doe" --email "jane@example.edu" \
    --phone "+44 1234 567890" --output my_qr.png

# Paint with a different bound state (0 = ground state)
uv run qrodinger --name "Jane Doe" --email "jane@example.edu" \
    --state 0 --output my_qr.png

# Brand colour, plus a print-ready SVG with identical geometry
uv run qrodinger --name "Jane Doe" --email "jane@example.edu" \
    --colour "#1e3a5f" --svg --output jane.png

# A whole team from a CSV (columns: name,title,org,email,phone,url,location[,slug])
uv run qrodinger --batch team.csv --colour "#1e3a5f" --svg --output team_codes/

# With a photo halftone in the centre (decoration only)
uv run qrodinger --name "Jane Doe" --email "jane@example.edu" \
    --photo photo.jpg --output my_qr.png

# With the photo embedded in the vCard, so it is saved with the contact
uv run qrodinger --name "Jane Doe" --email "jane@example.edu" \
    --embed-photo photo.jpg --output my_qr.png

# A complete art commission (six Scattering variants + Revival stills)
uv run qrodinger-commission photo.jpg --slug jane-wedding --out orders/jane
```

Every PNG is decoded back with OpenCV before it is saved; batch runs
write `manifest.csv` with each card's fingerprint and verified depth.

## Development

```bash
uv sync --all-extras
uv run pytest
uv run ruff check src tests
```

## Honest limitations

- PipeSchrod is a **1D radial** solver, so the styling is naturally
  radial — the wavefunction is a function of distance from the centre.
- The photo and the |ψ|² modulation **spend the same error-correction
  budget**: the stronger the art, the less damage the code tolerates.
  QRödinger stays conservative and lets verification, not hope, decide.
- An **embedded** photo spends *capacity* instead: the payload grows to
  near the QR maximum (version 40), error correction drops to M or L,
  and the dense module grid is harder for weak scanner apps, glare or
  small prints. The halftone mode keeps the payload small and robust;
  the embedded mode trades that robustness for a contact photo.
- OpenCV decoding is a good proxy for phone scanners, not a guarantee for
  every device, print size, or lighting condition. Test prints physically.
- The photo's brightness profile is already computed (and printed) as the
  planned **V(r) extension** — a future version will use the photo itself
  as the potential ("your face as a potential well") instead of only the
  hash-derived Cornell parameters. In this prototype the photo is used
  for the halftone overlay only.

## Eigenstate — art you can scan

QRödinger is also the engine behind **Eigenstate**, a pilot collection of
generative art where every piece is a working QR code painted by a
wavefunction. Each piece's payload is hashed into its own Cornell
potential, [PipeSchrod](https://pypi.org/project/pipeschrod/) solves the
Schrödinger equation for that system, and |ψ|² of one of its bound states
paints the code. No two payloads give the same spectrum, so no two pieces
can ever look alike — and the bound-state energies printed with each piece
are its **eigenvalue fingerprint**: anyone can re-run this code (privately, as
`LICENSE` permits) and verify them.

![Eigenstate pilot set — 12 pieces](pilot/contact-sheet.png)

The pilot set (`pilot/`) holds 12 pieces, #001–#012, with painting states
rotating across the ground, 1st, 2nd and 3rd excited states, each in its
own palette. Every piece was verified with a strict decoder: each
1200×1200 PNG scans back to its exact provenance payload. Rarity comes
from the physics itself — **#009** has 10 bound states, the richest
spectrum of the set, while **#007** has only 4 and therefore no E5.
Full traits (state, nodes, α/b, bound states, E1–E5 fingerprint,
modulation, palette) are in [`pilot/traits.md`](pilot/traits.md), and
`pilot/build_pilot.py` regenerates the set.

**Eigenportraits** are the personalised form: a person's own card data —
name, title, contact details — becomes the quantum system, so the artwork
is also their scannable business card. The first one,
[`pilot/eigenportrait-yasser.png`](pilot/eigenportrait-yasser.png), is
painted by the 2nd excited state at 100% modulation; change one letter of
the card and the entire spectrum changes.

The pilot pieces are not minted yet; the collection is being prepared for
a first drop, and each piece's QR currently resolves to this repository.

## Repository layout

```
src/qrodinger/          the installable library and CLIs
  vcard.py              vCard 3.0 building, folding, embedded photos
  spectrum.py           payload -> Cornell potential -> PipeSchrod spectrum
  render.py             QR matrix, |psi|^2 module rendering (PNG + SVG)
  decode.py             OpenCV verification (standard and strict)
  generate.py           the verify-and-dial-down generation loops
  cli.py                `qrodinger` (single card, batch CSV)
  codec.py              Base45 (QRodinger Book)
  fingerprint.py        photo scattering fingerprint
  vault.py              QRV1 Vault (optional `vault` extra)
  commissions.py        `qrodinger-commission` delivery builder
  art/scattering.py     Scattering Art renderer and the six variants
src/pipeschrod_td/      time-dependent engines: scattering, revival, phase
tests/                  unit, scientific-validation, vault and commission tests
pilot/ classics/ scattering/ revival/ book/
                        registered collections: pieces, traits, build scripts
registry/               certificate registry (JSON + verify page)
vault/                  Vault docs, Heirloom texts, `vault.py` wrapper
service/                the commission service description
website/                static sales website (see website/README.md)
docs/                   audit, validation, security, commercial plan
examples/               verified sample codes
```

The collection folders stay at the top level on purpose: the 35 registry
records and printed certificates link to `tree/main/<collection>`.

**Licence.** All rights reserved, code and artworks alike: see `LICENSE`.
You may view this repository and run the code privately to verify a
registered piece's fingerprint. Any other use needs written permission.
