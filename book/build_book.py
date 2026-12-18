#!/usr/bin/env python3
"""QRodinger Book prototype: a few pages of text -> a set of QRodinger codes.

Pipeline: text -> zlib (level 9) -> Base45 -> chunks with headers
(QRB1:<bookid>:<i>/<n>:) -> each chunk painted by QRodinger (Cornell
system from the chunk's own hash) -> strict-decode every chunk ->
reassemble -> decompress -> SHA-256 must match the original.
"""
import hashlib
import io
import os
import json
import sys
import zlib

import cv2
import numpy as np
import qrcode
from qrcode.constants import ERROR_CORRECT_M

import qrodinger as q
from qrodinger.codec import b45_decode, b45_encode

CHUNK = 1500  # base45 chars of data per code


def strict_decode(img) -> str:
    return q.decode_png(img) or ""


def main(path):
    text = open(path, encoding="utf-8").read()
    raw = text.encode("utf-8")
    book_id = hashlib.sha256(raw).hexdigest()[:8].upper()
    comp = zlib.compress(raw, 9)
    enc = b45_encode(comp)
    chunks = [enc[i:i + CHUNK] for i in range(0, len(enc), CHUNK)]
    n = len(chunks)
    print(f"original {len(raw)} B -> zlib {len(comp)} B "
          f"({100 * len(comp) / len(raw):.0f}%) -> base45 {len(enc)} chars "
          f"-> {n} codes; book {book_id}")

    payloads, meta = [], []
    for i, chunk in enumerate(chunks, 1):
        payload = f"QRB1:{book_id}:{i}/{n}:{chunk}"
        payloads.append(payload)
        alpha, b, mass = q.hash_to_potential(payload)
        r_grid, density, energies = q.solve_schrodinger(alpha, b, mass, state=2)
        qr = qrcode.QRCode(error_correction=ERROR_CORRECT_M, border=0)
        qr.add_data(payload)
        qr.make(fit=True)
        matrix = qr.get_matrix()
        img = None
        for strength in (1.0, 0.8, 0.6, 0.4):
            cand = q.render_qr(matrix, r_grid, density, strength, None, cell=24)
            if strict_decode(cand) == payload:
                img = cand
                break
        if img is None:
            raise SystemExit(f"chunk {i} failed to verify at any strength")
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "codes", f"book-{book_id}-{i}of{n}.png")
        img.save(out)
        meta.append({"chunk": i, "file": out.split('/')[-1],
                     "version": qr.version, "strength": strength,
                     "E1_E5": [round(float(e), 4) for e in energies[:5]]})
        print(f"chunk {i}/{n}: QR v{qr.version}, strength {strength:.0%}, "
              f"E1={energies[0]:.4f} -> {out.split('/')[-1]}")

    # Round trip: decode all, strip headers, reassemble, decompress.
    got = []
    for p in payloads:
        got.append(p.split(":", 3)[3])  # data itself may contain ':'
    back = zlib.decompress(b45_decode("".join(got)))
    ok = hashlib.sha256(back).hexdigest() == hashlib.sha256(raw).hexdigest()
    print("ROUND TRIP exact match:", ok)
    json.dump({"book_id": book_id, "source": path, "bytes": len(raw),
               "compressed": len(comp), "chunks": meta, "round_trip_ok": ok},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "book-manifest.json"), "w"),
              indent=2)


if __name__ == "__main__":
    main(sys.argv[1])
