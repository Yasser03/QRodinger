# QRödinger Registry 🧾

**The Certificate Book of Registered QRödinger Pieces**

Every piece made for QRödinger is entered here with its fingerprint. The
registry is what makes a piece *registered*: an image made elsewhere, even
with the same code, is not in this book.

---

## 📚 What Each Record Holds

- a registry ID: `CL-##` Classics, Solved · `ES-###` Eigenstate · `BK-…` Book chunks · `SC-##` Classics, Scattered · `RV-##` Revival States
- the collection, title and detail
- the potential family and number of bound states
- the bound-state energies E1–E5 (where the piece has a spectrum)
- a 12-character registry fingerprint
- a link to the piece's record on the website's Verify page (`verify.html#<ID>`)

---

## 📊 Current Contents (35 records)

| Collection | IDs | Pieces |
|------|---------|---------|
| Classics, Solved | CL-01 – CL-06 | 6 repainted paintings |
| Eigenstate pilot | ES-001 – ES-012 | 12 scannable QR artworks |
| QRödinger Book | BK-F20FC70C-1of5 … 5of5 | Alice, Chapter I, 5 chunks |
| Classics, Scattered | SC-01 – SC-06 | 6 Scattering Art pieces |
| Revival States | RV-01 – RV-06 | 6 Revival stills (legacy engine) |

---

## 🚀 Verify a Piece

Open [`index.html`](index.html) (a single self-contained page) and paste a
piece's energies or fingerprint. The same data is in
[`registry.json`](registry.json) for programmatic checks, and the website's
Verify page also decodes a dropped QR image in the browser and shows the
quantum system its payload defines.

> **Honest note:** a match shows that the numbers belong to a registered piece. It is a lookup, not a tamper-proof seal; signed certificates are on the roadmap.

### Adding a piece
Add the record to `registry.json` and to the embedded copy in `index.html` in
the same commit that publishes the piece, then run
`uv run python website/build.py` so the website's copy stays in step.

---

*Part of [QRödinger](../README.md) ⚛️ · All rights reserved*
