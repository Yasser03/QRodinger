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

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import qrodinger as q

B45 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
CHUNK = 1500  # base45 chars of data per code


def b45_encode(data: bytes) -> str:
    out = []
    for i in range(0, len(data) - 1, 2):
        x = data[i] * 256 + data[i + 1]
        e, x = divmod(x, 45 * 45)
        d, c = divmod(x, 45)
        out += [B45[c], B45[d], B45[e]]
    if len(data) % 2:
        x = data[-1]
        d, c = divmod(x, 45)
        out += [B45[c], B45[d]]
    return "".join(out)


def b45_decode(s: str) -> bytes:
    out = bytearray()
    for i in range(0, len(s) - 2, 3):
        x = B45.index(s[i]) + B45.index(s[i + 1]) * 45 + B45.index(s[i + 2]) * 45 * 45
        out += bytes([x // 256, x % 256])
    rem = len(s) % 3
    if rem == 2:
        out.append(B45.index(s[-2]) + B45.index(s[-1]) * 45)
    return bytes(out)


def strict_decode(img) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    arr = cv2.imdecode(np.frombuffer(buf.getvalue(), dtype=np.uint8),
                       cv2.IMREAD_COLOR)
    for det in (cv2.QRCodeDetector(), cv2.QRCodeDetectorAruco()):
        try:
            t, _, _ = det.detectAndDecode(arr)
        except Exception:
            t = ""
        if t:
            return t
    return ""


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
