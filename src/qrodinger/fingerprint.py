"""Scattering fingerprint of a photo — no cryptography dependency.

Lives outside ``qrodinger.vault`` so that commissions (which record the
fingerprint in traits.json) work without the optional ``vault`` extra.
"""

import hashlib

import numpy as np
from PIL import Image

from pipeschrod_td.scattering import scattering_field


def quantum_fingerprint(path, N=160):
    """Scattering fingerprint: two wavepackets over the photo terrain,
    probability-current field quantised to 1e-4 and hashed. Same photo
    + same solver parameters -> same fingerprint (verified: Yasser's
    portrait -> 1e54a279…ad1ed30c8 on repeated runs)."""
    img = Image.open(path).convert("RGB").resize((N, N), Image.LANCZOS)
    a = np.asarray(img).astype(float) / 255.0
    ux, uy, mag, W = scattering_field(a, N)
    h = hashlib.sha256()
    h.update(b"QRodinger-Vault-fingerprint-v1\0")
    for name, F in (("ux", ux), ("uy", uy), ("mag", mag), ("W", W)):
        q = np.round(F * 10000).astype("<i4")
        h.update(name.encode())
        h.update(q.tobytes())
    return h.hexdigest()
