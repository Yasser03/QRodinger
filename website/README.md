# QRödinger Website 🌐

**The Static Site That Sells the Studio**

Plain HTML, one stylesheet and one script: no framework, no server, and no
build step beyond regenerating the preview images. It sells three service lines:
portraits and keepsakes, business and events, and science outreach.

---

## 📚 Pages

| Page | Job |
|------|---------|
| `index.html` | Positioning, the three service lines, the process, the eight-style gallery, "See it move" videos, registry proof |
| `styles.html` | The Luminous collection: eight styles, two samples each, the physics in one line, an order button per style |
| `portraits.html` | Consumer commissions: tiers, Revival, privacy, FAQ |
| `business.html` | Business cards, team batches, campaign codes, event station, why it scans |
| `science.html` | The physics behind each style, measured accuracy, what is not claimed, workshops and exhibitions |
| `pricing.html` | Full price table and the quote builder |
| `order.html` | Enquiry form, prefilled from the quote; no photo or payment fields |
| `verify.html` | Registry check by energies or fingerprint; deep links (`verify.html#ES-003`) used by certificates and registry records; in-browser decoding of a dropped code (ZXing WebAssembly) |
| `vault-format.html` | The public QRV1 Vault specification and a short script that opens a vault with standard Python tools, so a customer's vault never depends on QRödinger |
| `privacy.html` | Privacy notice (draft; needs a UK GDPR review before launch) |

Prices live in one place: the `CAT` and `ADDONS` arrays at the top of
`assets/site.js`. The price table, the quote builder and the order form all
read them.

---

## 🚀 Before Going Live

Edit the `CONFIG` block at the top of `assets/site.js`:

- **`draft`**: `false` since the prices were approved on 18 Dec 2026. Set it to `true` to show a "draft prices" banner while testing new prices.
- **`formEndpoint`**: a form backend (Formspree, Tally or a Cloudflare Worker). Until it is set, the order form shows the request as text to copy, so nothing is lost and nothing pretends to send.
- **`contactEmail`** and **`studioUrl`**: the "Try the browser studio" button stays hidden until `studioUrl` is set.

Then finish `privacy.html`: name the data controller and a contact address,
and confirm the 30-day photo deletion promise matches fulfilment.

---

## 🛠️ Build and Preview

```bash
uv run python website/build.py          # previews and registry copy (about a minute)
cd website && python -m http.server 8000
```

`build.py` writes 640 px watermarked JPEG previews to `assets/previews/` (the
registered pieces plus 16 Luminous samples rendered from sample names and the
public-domain paintings in [`sources/`](sources/)) and copies
`registry/registry.json` to `data/registry.json`. Run it whenever a piece is
registered or a style changes. The web videos in `assets/video/` are 720 px
cuts of the `qrodinger-video` renders.

---

## ☁️ Hosting Stack

| Layer | Choice | Why |
|------|---------|---------|
| Site | Cloudflare Pages (or GitHub Pages) from `website/` | Free, global CDN, custom domain, nothing to patch |
| Enquiries | Formspree or Tally now; a Cloudflare Worker later | No code to start |
| Payments | Stripe Payment Links sent after preview; Stripe Invoicing for business | Matches pay-after-preview; no card data on the site |
| Photo intake | Private Cloudflare R2 bucket, presigned upload links, 30-day lifecycle rule | Deletion is automatic, which makes the privacy promise enforceable |
| Fulfilment | `qrodinger-commission`, `qrodinger --batch` and `qrodinger-video` on one small VM or a queue worker | The validated Python engines stay the source of truth |
| Analytics | Cloudflare Web Analytics or Plausible | No cookie banner needed |

---

## 🛡️ How the Site Protects the Work

- Only 640 px watermarked previews and 720 px videos are published; print-quality files never touch the site.
- QR previews keep their mark in the quiet zone, so they still scan: that is their point as proof.
- The Verify page shows that a piece matches its record without handing out the generator: decoding runs in the browser and only reads the payload.
- The repository itself still holds full-resolution pieces; see "Protecting the Work" in the [roadmap](../docs/roadmap.md).

---

*Part of [QRödinger](../README.md) ⚛️ · All rights reserved*
