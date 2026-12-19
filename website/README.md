# QRödinger sales website

A static site: plain HTML, one stylesheet and one script, no framework and no
build step beyond regenerating the preview images. It sells the three service
lines in `docs/commercial-plan.md`: portraits, business and events, and science
outreach.

| Page | Job |
|---|---|
| `index.html` | Positioning, the three service lines, the process, the eight-style gallery, proof (registry) |
| `styles.html` | The Luminous collection: eight styles, two samples each, the physics in one line, an order button per style |
| `portraits.html` | Consumer commissions: tiers, Revival, privacy, FAQ |
| `business.html` | Business cards, team batches, campaign codes, event station, why it scans |
| `science.html` | The physics, measured accuracy, what is not claimed, workshops and exhibitions |
| `pricing.html` | Full price table and the quote builder |
| `order.html` | Enquiry form, prefilled from the quote; no photo or payment fields |
| `verify.html` | Registry check by energies or fingerprint; in-browser decoding of a dropped code |
| `privacy.html` | Draft privacy notice (needs UK GDPR review before launch) |

Prices live in one place: the `CAT` and `ADDONS` arrays at the top of
`assets/site.js`. The price table, quote builder and order form all read them.

## Before going live

Edit the `CONFIG` block at the top of `assets/site.js`:

- `draft`: set to `false` on 18 Dec 2026 once the prices were approved.
  Set it back to `true` to show the "draft prices" banner while testing
  new prices.
- `formEndpoint`: a form backend URL (Formspree, Tally, or a Cloudflare
  Worker). Until it is set, the order form shows the request as text to copy,
  so nothing is lost and nothing pretends to send.
- `contactEmail` and `studioUrl` (the in-browser studio; the "Try the browser
  studio" button stays hidden until this is set).

Then finish `privacy.html`: name the data controller and a contact address,
and confirm the 30-day photo deletion promise matches how fulfilment works.

## Regenerate previews and registry data

```bash
uv run python website/build.py
```

This writes 640 px watermarked JPEG previews to `assets/previews/` (the
registered pieces plus 16 Luminous samples rendered from sample names and the
public-domain paintings in `sources/`) and copies `registry/registry.json` to
`data/registry.json`. Run it whenever a piece is added to the registry or a
style changes. It takes about a minute.

## Local preview

```bash
cd website && python -m http.server 8000
```

## Hosting stack (recommended)

| Layer | Choice | Why |
|---|---|---|
| Site | Cloudflare Pages (or GitHub Pages) from `website/` | Free, global CDN, custom domain, no server to patch |
| Enquiries | Formspree or Tally now; a Cloudflare Worker later | Zero code to start |
| Payments | Stripe Payment Links sent after preview; Stripe Invoicing for business | Matches pay-after-preview; no card data on the site |
| Photo intake | Private Cloudflare R2 bucket with presigned upload links and a 30-day lifecycle rule | Upload link sent after the order is confirmed; deletion is automatic, which makes the privacy promise enforceable |
| Fulfilment | `qrodinger-commission` and `qrodinger --batch` on one small VM or a queue worker | The validated Python engines stay the source of truth |
| Analytics | Cloudflare Web Analytics or Plausible | No cookie banner needed |

## How the site protects the work

- Only 640 px watermarked previews are published. Print-quality files (1500 px
  and up) never touch the website.
- QR previews keep their mark in the quiet zone, so they still scan. That is
  the point of them as proof.
- The verify page shows that a piece matches its record. It does not hand out
  the generator: decoding runs in the browser and only reads the payload.
- The repository itself still publishes full-resolution pieces. See
  "Protecting the IP" in `docs/commercial-plan.md` for what to move out.
