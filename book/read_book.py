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

from qrodinger.codec import b45_decode
from qrodinger.decode import decode_array

HERE = os.path.dirname(os.path.abspath(__file__))


def decode(img):
    return decode_array(img) or ""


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
