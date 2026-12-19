# QRodinger — Website Evaluation (Phase 6) 🌐

> 📌 **Snapshot of 18 December 2026.** Paths, prices and decisions are as of that date; the [README](../README.md) and the [commercial plan](commercial-plan.md) describe the current state.

Date: 18 December 2026

---

## 🛠️ What Phase 6 fixed first

Two known defects on the existing public-facing assets outranked
any new build:

1. **Service page** carried an internal launch-strategy section
   (Etsy / Ko-fi / Fiverr / print-on-demand cards with fee and reach
   commentary). Removed in full, both languages — the page is now
   safe to share when the owner chooses.
2. **In-browser App** ran the legacy Revival mathematics (extent
   ±3.4 on the photo grid, self-referential 100.0% fidelities) and
   sealed Vaults at 310,000 PBKDF2 rounds. Aligned with the repo:
   - Revival now uses the validated configuration (internal grid
     512, extent √(2M+1)+0.5 ≈ 9.04 at its 36 modes; measured Gram
     deviation 0.0003, capture ≈ 0.86 on a detailed test image) and
     shows the honest per-photo capture; fidelities are measured
     against the true initial state.
   - Vault seals at 600,000 rounds; opening already read the count
     from the container, so legacy containers still open (Phase 4
     condition 3 is thereby closed on both directions).
   - UI copy no longer claims an "exact" basis or exact revival;
     the byte-for-byte restore wording stays, because it is true.

---

## ❓ The question: dedicated website, or launch on what exists?

The master plan proposed Next.js + FastAPI + Stripe. Evaluated
against what the two Spaces already do:

| | Spaces (current) | Dedicated site (Next.js + FastAPI + Stripe) |
|---|---|---|
| Cost | [price removed] | Domain + hosting ≈ [price removed]/mo, plus build time (days) and ongoing maintenance |
| Photo privacy | Perfect: all computation in the visitor's browser, photo never uploaded | Server-side generation would upload customer photos (privacy + storage duties); client-side keeps parity but then the backend adds little |
| Payments | None — ordering via the Academy Facebook Page conversation (already the decided channel) | Stripe checkout, automated delivery |
| Trust surface | Muse-hosted link; no custom domain | Own domain, full branding, analytics, SEO |
| Delivery | Customer downloads from the App; commissions built with `commissions.py` | Automated fulfilment possible |

---

## ✅ Recommendation

**Launch on the fixed Spaces + Facebook ordering; build the
dedicated site only when a trigger fires.** The product's bottleneck
today is not checkout friction — it is the first paying customers
(Phase 7). A bespoke stack bought now would be engineering ahead of
evidence, and it would *weaken* the strongest privacy claim ("your
photo never leaves your device") if generation moved server-side.

Triggers to revisit, any one suffices:

- Order volume reaches ~10/month (manual fulfilment starts to hurt).
- A channel partner or marketplace requires a standalone site.
- Paid ads become viable (they need a landing page with analytics
  and a custom domain to convert).

If built then, keep generation client-side (port the same JS
engines), use FastAPI only for orders/Stripe webhooks/delivery
links, and keep `commissions.py` as the fulfilment backend of
record — the validated Python engines remain the source of truth
either way.

---

*Part of the [QRödinger documentation](README.md) ⚛️ · All rights reserved*
