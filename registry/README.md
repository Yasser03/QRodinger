# QRodinger Registry

**The certificate book of genuine QRodinger pieces.**

QRodinger's code can be inspected, and anyone can re-run it to check
a fingerprint (as `LICENSE` permits). The registry is what makes a piece *genuine*: every piece
Memo produces for QRodinger is entered here with its eigenvalue
fingerprint, and only pieces in this registry are certified.

Each record carries:

- a registry ID (`CL-##` Classics, `ES-###` Eigenstate pilot,
  `BK-…` QRodinger Book chunks)
- the collection, title and detail
- the potential family and number of bound states
- the E1–E5 bound-state energies (the piece's fingerprint spectrum)
- a short 12-hex registry fingerprint derived from the spectrum
- a source link to where the piece lives in this repo

## Verify a piece

Open [`index.html`](index.html) (download it, or serve this folder —
it is a single self-contained page) and paste a piece's E1–E5
energies: it answers **✓ Genuine QRodinger piece** with the record,
or rejects values that match nothing. The same data is in
[`registry.json`](registry.json) for programmatic checks.

## Current contents (35 records)

| Collection | IDs | Pieces |
|---|---|---|
| Classics, Solved | CL-01 – CL-06 | 6 Eigenphoto transformations |
| Eigenstate pilot | ES-001 – ES-012 | 12 scannable QR artworks |
| QRodinger Book | BK-F20FC70C-1of5 … 5of5 | Alice Chapter I, 5 chunks |
| Classics, Scattered | SC-01 – SC-06 | 6 Scattering Art pieces |
| Revival States | RV-01 – RV-06 | 6 Revival stills (legacy engine) |

New pieces are added to `registry.json` (and the embedded copy in
`index.html`) in the same commit that publishes the piece.

*Part of [QRodinger](../README.md).*
