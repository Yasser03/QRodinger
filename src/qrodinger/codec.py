"""Base45 (RFC 9285 alphabet) — the alphanumeric-mode-friendly encoding
the QRodinger Book uses for compressed chunks."""

B45 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"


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
    if len(s) % 3 == 2:
        out.append(B45.index(s[-2]) + B45.index(s[-1]) * 45)
    return bytes(out)
