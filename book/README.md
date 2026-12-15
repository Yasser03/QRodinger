# QRodinger Book

**A few pages of text, stored in QR codes that are also quantum art.**

A single QR code holds at most ~2.9 KB, so a book chapter does not fit
in one — and QRodinger does not pretend otherwise. A QRodinger Book
splits the text across a numbered set of codes:

1. **Compress** — the text is zlib-compressed (English prose shrinks
   to ~40% of its size).
2. **Encode** — the compressed bytes are Base45-encoded, the alphabet
   QR's alphanumeric mode is built for.
3. **Chunk** — the stream is cut into chunks, each prefixed with a
   header: `QRB1:<book-id>:<chunk>/<total>:` — so a reader knows the
   order, which book a chunk belongs to, and can *prove* a chunk is
   missing.
4. **Paint** — each chunk is painted by QRodinger exactly like a
   normal QRodinger code: the chunk hashes to a Cornell potential,
   PipeSchrod solves it, |ψ|² of the 2nd excited state modulates the
   modules. Every chunk carries its own eigenvalue fingerprint
   (recorded in `book-manifest.json`).

## Demo: Alice, Chapter I

`alice-chapter-1.txt` is Chapter I of *Alice's Adventures in
Wonderland* (public domain, Project Gutenberg): **11,777 bytes**
(≈ 5–6 printed pages).

- zlib → **4,998 bytes (42%)** → Base45 7,497 chars → **5 codes**
- each code: QR version 26, error correction M, 100% modulation
- all five strict-decoder verified; the round trip (decode all five,
  reassemble, decompress) reproduces the chapter **byte-for-byte,
  SHA-256 verified** — and the codes have been scanned successfully
  with an ordinary phone scanner app.

The codes are in [`codes/`](codes/).

## Read it back

```bash
uv run read_book.py   # decodes codes/*.png, prints the chapter
```

## Scanning guidance (learned the hard way)

Dense codes need room: display or print each code at **800 px wide or
more** (≈ 70 mm+ in print). A contact sheet of shrunken codes will
not scan — present codes one at a time, full size. A future
phone-friendly edition will use roughly half-size chunks (~9 codes
for this chapter) so each code scans at postcard size.

## Build your own

```bash
uv run build_book.py your-text.txt   # writes codes/ + book-manifest.json
```

*Part of [QRodinger](../README.md). The book format (`QRB1`) is a
prototype — chunk size, encoding and the reader app are all open to
evolve.*
