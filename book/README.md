# QRödinger Book 📖

**A Few Pages of Text, Stored in QR Codes That Are Also Quantum Art**

One QR code holds at most about 2.9 KB, so a chapter does not fit in one, and
QRödinger does not pretend otherwise. A QRödinger Book splits the text across
a numbered set of codes, each painted by its own wavefunction.

---

## 🔬 How It Works

1. **Compress.** The text is zlib-compressed (English prose shrinks to about 40%).
2. **Encode.** The bytes are Base45-encoded, the alphabet QR's alphanumeric mode is built for.
3. **Chunk.** Each chunk carries a header `QRB1:<book-id>:<chunk>/<total>:`, so a reader knows the order, the book, and can prove a chunk is missing.
4. **Paint.** Each chunk is painted like any Quantum QR: its hash sets a Cornell system, PipeSchrod solves it, and |ψ|² of the 2nd excited state sizes the modules. Every chunk's energies are recorded in `book-manifest.json`.

---

## 🎯 Demo: Alice, Chapter I

`alice-chapter-1.txt` is Chapter I of *Alice's Adventures in Wonderland*
(public domain, Project Gutenberg).

| Step | Result |
|------|---------|
| Source | 11,777 bytes (about 5–6 printed pages) |
| zlib | 4,998 bytes (42%) |
| Base45 | 7,497 characters |
| Codes | 5 × QR version 26, error correction M, 100% modulation |
| Round trip | decode all five, reassemble, decompress: byte-for-byte, SHA-256 verified |

The codes are in [`codes/`](codes/) and have also been read with an ordinary
phone scanner app.

---

## 🚀 Quick Start

```bash
uv run python book/read_book.py                 # decode codes/*.png and print the chapter
uv run python book/build_book.py your-text.txt  # writes codes/ and book-manifest.json
```

### Scanning guidance
Dense codes need room: show or print each code at **800 px wide or more**
(about 70 mm in print), one at a time. A contact sheet of shrunken codes will
not scan. A phone-friendly edition would use half-size chunks (about nine
codes for this chapter).

---

*Part of [QRödinger](../README.md) ⚛️ · The `QRB1` format is a prototype · All rights reserved*
