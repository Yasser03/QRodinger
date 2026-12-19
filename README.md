# QRödinger ⚛️

**Quantum Mechanics, Rendered as Light**

[![Python version](https://img.shields.io/badge/python-3.10+-blue?logo=python&logoColor=white)](pyproject.toml)
[![License: All rights reserved](https://img.shields.io/badge/license-all%20rights%20reserved-red)](LICENSE)
[![CI](https://github.com/Yasser03/QRodinger/actions/workflows/python-ci.yml/badge.svg?branch=main)](https://github.com/Yasser03/QRodinger/actions/workflows/python-ci.yml)
[![Status](https://img.shields.io/badge/status-active-green?logo=github&logoColor=white)](https://github.com/Yasser03/QRodinger)

A studio engine that turns a photo, a name, a date or a business card into
art and scannable QR codes computed from solutions of Schrödinger's equation.
Every input becomes a real quantum system; the system is solved; the solution
is rendered as light. No two inputs give the same piece, every piece can be
reproduced from its recorded parameters, and every QR code is decoded before
it is saved.

![The QRödinger ecosystem](docs/images/ecosystem.png)

```python
from qrodinger import build_vcard, generate
from qrodinger.art.luminous import render

# A one-of-a-kind artwork from words alone
art, params = render("mandala", "Jane & Omar, 12 June 2027")
art.save("wedding-mandala.png")

# A portrait drawn by a matter wave
portrait, _ = render("wavefront", "Anna", photo="anna.jpg", palette="neon")

# A business card that scans, painted by its own wavefunction
card = build_vcard(name="Jane Doe", title="Researcher", email="jane@example.edu")
generate(card, output="jane-card.png")
```

> **💡 Plain calls, no pipes:** QRödinger has no pipeline syntax and no
> pipe operator. Each function takes your input and returns its result: a
> PIL image plus a dictionary of every parameter that defines the piece.
> The Schrödinger solving happens inside, using
> [PipeSchrod](https://github.com/Yasser03/pipeschrod) and the bundled
> time-dependent engines.

---

## 🌟 Why QRödinger?

### **Real physics, not filters**
Each style is a genuine solution of Schrödinger's equation: bound states of a
Cornell potential, superposed oscillator eigenstates, wavepackets propagated
through a photo, quantum trajectories. Colours are display choices; geometry
is computed.

### **Yours alone, and reproducible**
A seed (a name, a date, a message or a photo's bytes) fixes every quantum
number. The same seed always gives the same piece; change one letter and you
get a different physical system.

### **Key Features**
- 🎨 **Eight Luminous styles** - portraits, mandalas, light trails and more, all rendered as additive light.
- 🎬 **Physics in motion** - perfect video loops and simulation reveals, H.264 for social media.
- 📇 **Quantum QR codes** - standard vCards whose module sizes follow |ψ|², verified by decoding.
- 🏷️ **Brand-ready output** - brand colours, print-ready SVG, whole teams from a CSV.
- 🧾 **Registry and fingerprints** - every piece recorded with the parameters and energies that define it.
- 🔐 **The Vault** - a photo sealed with AES-256-GCM under a key bound to its own artwork.
- 📦 **Commission builder** - one command turns a customer's photo into a complete, hashed delivery folder.

---

## 🚀 Quick Start

### Installation
QRödinger uses [uv](https://docs.astral.sh/uv/); dependencies are pinned in `uv.lock`.

```bash
# Core: QR codes, Luminous art, videos, commissions
uv sync

# Everything, including the Vault (needs cryptography) and dev tools
uv sync --all-extras
```

### Command-line tools

| Command | Purpose | Example |
|------|---------|---------|
| `qrodinger` | Quantum QR codes | `qrodinger --name "Jane Doe" --email jane@example.edu --svg` |
| `qrodinger-art` | Luminous stills | `qrodinger-art mandala --seed "Jane & Omar" --out art/` |
| `qrodinger-video` | Luminous videos | `qrodinger-video wavefront --photo anna.jpg --out anna.mp4` |
| `qrodinger-commission` | Customer deliveries | `qrodinger-commission photo.jpg --slug jane --out orders/jane` |
| `qrodinger-vault` | Seal and open photo vaults | `qrodinger-vault encrypt photo.jpg - photo.qrvault` |

### Hello Quantum World!
```python
from qrodinger.art.luminous import render

img, params = render("quasicrystal", "Hello, world")
img.save("hello.png")

print(params["fold"], params["palette"])
# the symmetry and colourway your words chose
```

---

## 📚 Core Concepts

### Seeds
Every function that makes art takes a **seed**: text (a name, a date, a
message) or bytes (usually a photo's file contents). The seed is hashed with
SHA-256 and the hash sets the quantum numbers, the moment in time and the
colourway. Choosing a palette by hand never changes the geometry.

### The parameters dictionary
Every render returns `(image, params)`. `params` records the style, a short
seed tag, the physical parameters and the palette, so a piece can be
registered, certified and regenerated.

### Core functions

| Function | Purpose | Example |
|------|---------|---------|
| `render()` | Any Luminous style | `render("trails", "Acme Labs", size=2000)` |
| `build_vcard()` | A vCard 3.0 payload | `build_vcard(name="Jane Doe", phone="+44 …")` |
| `generate()` | A verified Quantum QR | `generate(card, output="jane.png", colour=(30, 58, 95))` |
| `hash_to_potential()` | Text → Cornell parameters | `alpha, b, mass = hash_to_potential(card)` |
| `solve_schrodinger()` | The radial spectrum | `r, density, energies = solve_schrodinger(alpha, b, mass)` |
| `make_clip()` | A loop or reveal video | `make_clip("mandala", "Leo", "leo.mp4")` |
| `build_delivery()` | A complete commission | `build_delivery("photo.jpg", "jane", "orders/jane")` |

> *Full signatures are in the docstrings of `qrodinger`, `qrodinger.art.luminous` and `qrodinger.art.motion`.*

---

## 🎨 The Luminous Collection

![The Luminous Collection](docs/images/luminous-collection.png)

| Style | Physics | Made from | Moves |
|------|---------|---------|---------|
| **Wavefront Portrait** | A matter wave propagated through the photo with the paraxial Schrödinger equation; its wavefronts are the lines, glowing with the photo's brightness | Photo | Reveal |
| **Quantum Mandala** | 2D oscillator eigenstates whose angular momenta share a factor k: exact k-fold symmetry | Words | Perfect loop |
| **Light Trails** | de Broglie–Bohm trajectories of colliding wavepackets around a well | Words (photo optional) | Reveal |
| **Silk Current** | The probability current of wavepackets crossing the photo's terrain | Photo | – |
| **Resonance** | Degenerate eigenmodes of a square quantum billiard (n² + m² = E) | Words | – |
| **Quasicrystal** | A free-particle eigenstate of n equal-energy plane waves | Words | Perfect loop |
| **Orbital Nebula** | Hydrogen superpositions sampled as a cloud of stars | Words | – |
| **Wave Ribbons** | A 1D wavepacket's Re ψ and Im ψ traced through time | Words | Reveal |

```python
from qrodinger.art.luminous import render

render("mandala", "Baby Leo, 3 March")[0].save("leo.png")
render("silk", b"any bytes", photo="home.jpg", palette="jade")[0].save("home.png")
render("wavefront", "Mum", photo="mum.jpg", size=3000)[0].save("mum.png")
```

```bash
# Every style for one photo, with each piece's parameters as JSON
uv run qrodinger-art all --photo portrait.jpg --out art/
```

![How a piece is made](docs/images/how-it-works.png)

---

## 🎬 Physics in Motion

Every frame is the equation a moment later, never a decorative effect.

- **Quantum Mandala**: the superposition evolves through one full period. Its energies are integers, so the loop closes exactly (tested).
- **Quasicrystal**: the stationary state's phase flows while its density stays still (period π).
- **Light Trails, Wavefront Portrait, Wave Ribbons**: revealed as the simulation runs, then held.

```python
from qrodinger.art.motion import make_clip, make_reel

make_clip("mandala", "Baby Leo, 3 March", "leo-loop.mp4", seconds=10)
make_clip("wavefront", "Anna", "anna.mp4", photo="anna.jpg", palette="neon")
make_reel([("mandala", "Jane & Omar", None, None, 4.0),
           ("trails", "Baby Leo", None, None, 4.5)], "reel.mp4")   # 1080×1920
```

Output is H.264 MP4 (yuv420p, faststart) through ffmpeg, which is what
Instagram, TikTok, Facebook and YouTube Shorts expect.

---

## 📇 Quantum QR Codes

![Quantum QR](docs/images/quantum-qr.png)

A business-card QR code whose *styling* comes from solving the Schrödinger
equation, while the payload stays an ordinary vCard any phone camera reads.

1. **The payload stays standard.** Card fields become a vCard 3.0 string, encoded with error correction **level H** (about 30% of modules can be damaged and the code still scans). That tolerance is the budget that pays for the art.
2. **The data becomes a quantum system.** The vCard is hashed with SHA-256; hash bytes set a Cornell potential (α ∈ [0.30, 0.70], b ∈ [0.10, 0.25], m₁ = m₂ ∈ [1.0, 5.0]).
3. **Solve.** PipeSchrod's Fourier Grid Hamiltonian solver gives the bound states on a 200-point radial grid. The first energies are the card's **quantum fingerprint**.
4. **|ψ|² paints the modules.** Each data module is drawn at a size set by |ψ(r)|² at its distance from the centre; finder, timing and alignment patterns are never touched. The default painter is the 2nd excited state, whose two radial nodes carve a bold ring.
5. **Always verify.** Every render is decoded with OpenCV and compared with the exact vCard. If it fails, the modulation is dialled down (100% → 80% → … → plain) until it scans.

```bash
# A card, its print-ready SVG, in a brand colour
uv run qrodinger --name "Jane Doe" --email jane@example.edu --colour "#1e3a5f" --svg --output jane.png

# A whole team from a spreadsheet (name, title, org, email, phone, url, location)
uv run qrodinger --batch team.csv --colour "#1e3a5f" --svg --output team_codes/

# The photo inside the vCard, so it is saved with the contact
uv run qrodinger --name "Jane Doe" --embed-photo photo.jpg --output jane.png
```

| Sample | Details |
|------|---------|
| ![Card](examples/sample_business_card_qr.png) | Painted by the 2nd excited state at 100% modulation. Fingerprint E1–E5 = 3.7944, 4.5636, 5.0491, 5.4462, 5.7963 GeV. |
| ![Card with photo](examples/sample_business_card_qr_photo.png) | Photo embedded in the vCard: 96×96 JPEG, QR version 40, level L, 60% modulation. Some contact apps (notably iOS Contacts) ignore embedded vCard photos. |

> **Honest note:** the energies are a consistency check, not a seal. Anyone can regenerate matching energies for an edited card, so proving who issued a piece needs a signature (on the roadmap).

---

## 🖼️ Collections & Registry

| Collection | What it is | Where |
|------|---------|---------|
| **Eigenstate** | 12 scannable QR artworks, each painted by a bound state of its own payload's system | [pilot/](pilot/) |
| **Classics, Solved** | Six public-domain paintings solved as quantum systems and repainted by three of their eigenstates | [classics/](classics/) |
| **Classics, Scattered** | The same paintings as Scattering Art | [scattering/](scattering/) |
| **Revival States** | A portrait encoded as a wavefunction, dissolving and reviving | [revival/](revival/) |
| **QRödinger Book** | Alice in Wonderland, Chapter I, stored in five painted QR codes | [book/](book/) |
| **Registry** | 35 certified records with their fingerprints, and a verify page | [registry/](registry/) |

---

## 🔐 The Vault

A commission's artwork is one-way: nobody can turn it back into the photo.
The Vault keeps both: the photo's bytes sealed with AES-256-GCM, under a key
derived from the owner's passphrase and the photo's scattering fingerprint.
The passphrase is the security. See [vault/](vault/).

```bash
uv run qrodinger-vault encrypt photo.jpg - photo.qrvault   # "-" prompts for the passphrase
uv run qrodinger-vault decrypt photo.qrvault - restored.jpg
```

---

## 💼 Services

QRödinger is sold as portraits and keepsakes, business and event codes, and
science outreach. The sales website lives in [website/](website/), the
service description in [service/](service/), and prices, strategy and
decisions in the [commercial plan](docs/commercial-plan.md).

| Line | From |
|------|---------|
| Portrait commissions (pay after preview) | [price removed] |
| Quantum business card | [price removed] |
| Team cards | [price removed] per person + [price removed] setup |
| Outreach workshop | [price removed] |
| Live eigenportrait station | [price removed] per day |

---

## 🔬 Honest Science

**Measured** (see [validation](docs/validation-2026-12-18.md)):
- The scattering solver matches the analytic spreading of a free Gaussian packet (0.0% difference, norm kept to 1 × 10⁻⁶).
- The validated Revival engine: Gram deviation 0.009, norm drift ≤ 7 × 10⁻⁴, 96% of a detailed image captured.
- Every QR render is decoded before it is saved; the registered pieces also decode with ZXing.

**Not claimed:**
- No quantum hardware and no quantum advantage: these are classical simulations and exact solutions computed on an ordinary computer.
- Not the exact evolution of an unprojected photo; a scattering piece is defined at its stated resolution and parameters.
- Pixels can differ across library versions (Pillow, OpenCV); the physics and fingerprints do not.

---

## 📊 Performance

Approximate time per piece on the development VM (single core, cold start):

| Style | 800 px | Notes |
|------|---------|---------|
| Mandala, Resonance, Quasicrystal, Ribbons, Wavefront | 0.3 – 0.7 s | analytic states or a 1D propagation |
| Orbital Nebula | ~1.7 s | 3D sampling |
| Silk Current | ~4 s | 2D wavepacket simulation |
| Light Trails | ~18 s | 2D simulation plus 3,200 trajectories (cached for video frames) |

A 10-second 1080p loop renders in about 8 minutes.

---

## 🗂️ Repository Layout

```
src/qrodinger/          the library and command-line tools
  vcard.py · spectrum.py · render.py · decode.py · generate.py · cli.py
  codec.py · fingerprint.py · vault.py · commissions.py
  art/luminous.py       the eight Luminous styles
  art/motion.py         loops, reveals, reels
  art/scattering.py     Scattering Art and its six variants
src/pipeschrod_td/      time-dependent engines: scattering, revival, phase
tests/                  56 tests: physics, rendering, vault, commissions, motion
pilot/ classics/ scattering/ revival/ book/    registered collections
registry/               certificate registry (JSON and a verify page)
vault/                  Vault documentation and Heirloom texts
website/                the static sales website
service/                the commission service
docs/                   reports, the commercial plan, illustrations
examples/               verified sample codes
```

The collection folders stay at the top level on purpose: registry records and
printed certificates link to `tree/main/<collection>`.

---

## 🧪 Development

```bash
uv sync --all-extras
uv run pytest            # 56 tests
uv run ruff check src tests
uv run python docs/images/build_illustrations.py    # regenerate these README images
uv run python website/build.py                      # regenerate website previews
```

CI runs the suite on Python 3.10 – 3.13, lints, builds the wheel and smoke-tests every command.

---

## 🎓 Learning Resources
- **[Documentation index](docs/README.md)** - every report and plan in one place.
- **[Scientific validation](docs/validation-2026-12-18.md)** - what is measured and what may be claimed.
- **[PipeSchrod-TD](src/pipeschrod_td/README.md)** - the time-dependent engines.
- **[Commercial plan](docs/commercial-plan.md)** - services, pricing, roadmap and IP.
- **[Website](website/README.md)** - how the sales site is built and deployed.

---

## 🤝 Contributing
QRödinger is a proprietary studio project. Bug reports and ideas are welcome
as issues; code contributions need a written agreement first, because every
contribution becomes part of an all-rights-reserved product.

---

## 📜 License
All rights reserved, code and artworks alike. You may view this repository
and run the code privately to verify a registered piece's fingerprint; any
other use needs written permission. See [LICENSE](LICENSE).

---

## 📖 Related Projects

QRödinger is built on the **Pipe** ecosystem's physics engine, while keeping
its own API to plain function calls:
- [PipeSchrod](https://github.com/Yasser03/pipeschrod) - 1D Schrödinger and Salpeter solvers; the bound-state engine behind every Quantum QR.
- [PipeFrame](https://github.com/Yasser03/pipeframe) - DataFrame manipulation using python pipes.
- [PipePlotly](https://github.com/Yasser03/pipeplotly) - Grammar-of-graphics charting using python pipes.
- [PipeScrape](https://github.com/Yasser03/pipescraper) - Structural web scraping using python pipes.

---

## 📝 How to Cite

```bibtex
@software{qrodinger,
  author = {Mustafa, Yasser},
  title = {QRödinger: Quantum Mechanics, Rendered as Light},
  url = {https://github.com/Yasser03/QRodinger},
  year = {2026}
}
```

---

## 📈 Roadmap

### Current (v0.3.0)
- ✅ Eight Luminous styles, deterministic in their seeds
- ✅ Loops, reveals and captioned vertical reels
- ✅ Quantum QR with brand colour, SVG and CSV batches
- ✅ Commission builder with hashed deliveries
- ✅ Vault (QRV1) with security review and tests
- ✅ Static sales website with quote builder and verify page

### Upcoming
- [ ] Signed certificates (Ed25519) for registry records
- [ ] A second decoder gate (OpenCV and ZXing) before delivery
- [ ] Logo or monogram in the centre of business codes
- [ ] Live event station app
- [ ] Vault QRV2 (Argon2id, authenticated header)

---

## 👨‍💻 Author
**Dr. Yasser Mustafa**

*AI & Data Science Specialist | Theoretical Physics PhD*

- 🎓 PhD in Theoretical Nuclear Physics
- 🔗 [GitHub](https://github.com/Yasser03)

**QRödinger** began as a single question: what if a QR code were painted by
the wavefunction of its own contents? It grew into a studio engine that turns
anything personal into a solved quantum system, and then into light.

---

## 💬 Community
- **Issues**: report bugs or request features
- **Orders and licensing**: through the website's order form

**Built with ❤️ for people who want something nobody else can have**

*Your photo, your name, your date: solved, and rendered as light ⚛️*
