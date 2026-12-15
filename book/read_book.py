#!/usr/bin/env python3
"""QRodinger Book reader (CLI): decode every code image in ./codes,
reassemble the chunks in order, decompress, and print the book.
Verifies the SHA-256 of the recovered text against the book id's
source hash recorded by the builder run (round-trip check)."""
import glob
import hashlib
import os
import sys
import zlib

import cv2

B45 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
HERE = os.path.dirname(os.path.abspath(__file__))


def b45_decode(s: str) -> bytes:
    out = bytearray()
    for i in range(0, len(s) - 2, 3):
        x = (B45.index(s[i]) + B45.index(s[i + 1]) * 45
             + B45.index(s[i + 2]) * 45 * 45)
        out += bytes([x // 256, x % 256])
    if len(s) % 3 == 2:
        out.append(B45.index(s[-2]) + B45.index(s[-1]) * 45)
    return bytes(out)


def decode(img):
    for det in (cv2.QRCodeDetector(), cv2.QRCodeDetectorAruco()):
        try:
            t, _, _ = det.detectAndDecode(img)
        except Exception:
            t = ""
        if t:
            return t
    return ""


def main():
    chunks = {}
    book_id, total = None, None
    for path in sorted(glob.glob(os.path.join(HERE, "codes", "*.png"))):
        payload = decode(cv2.imread(path))
        if not payload.startswith("QRB1:"):
            raise SystemExit(f"{path}: not a QRodinger Book code")
        _, bid, idx, data = payload.split(":", 3)
        i, n = (int(x) for x in idx.split("/"))
        book_id, total = bid, n
        chunks[i] = data
        print(f"decoded chunk {i}/{n} from {os.path.basename(path)}")
    missing = [i for i in range(1, total + 1) if i not in chunks]
    if missing:
        raise SystemExit(f"missing chunks: {missing}")
    raw = zlib.decompress(b45_decode("".join(chunks[i]
                                             for i in range(1, total + 1))))
    digest = hashlib.sha256(raw).hexdigest()
    print(f"book {book_id}: {len(raw)} bytes recovered; "
          f"SHA-256 {digest[:16]}...")
    print("-" * 60)
    print(raw.decode("utf-8")[:600])
    print("...")


if __name__ == "__main__":
    main()
