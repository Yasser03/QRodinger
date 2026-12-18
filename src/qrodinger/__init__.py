"""QRödinger — QR codes and artworks painted by Schrödinger-equation solutions.

Public API (kept import-compatible with the former single-file module, so
``import qrodinger as q; q.hash_to_potential(...)`` still works):

- vCard:     build_vcard, fold_vcard_line, prepare_photo_jpeg
- physics:   hash_to_potential, solve_schrodinger, solve_radial, count_nodes
- rendering: build_matrix, protected_mask, render_qr, render_svg
- verify:    decode_png, decode_array
- pipelines: generate, generate_embed_photo
- CLI:       main  (console script ``qrodinger``)

Sub-packages: ``qrodinger.art`` (Scattering Art), ``qrodinger.commissions``
(delivery builder), ``qrodinger.fingerprint`` and ``qrodinger.vault``
(the latter needs the ``vault`` extra).
"""

from .cli import main
from .decode import decode_array, decode_png
from .decode import normalise as _norm  # noqa: F401  (legacy name)
from .generate import PHOTO_LADDER, generate, generate_embed_photo
from .render import build_matrix, protected_mask, render_qr, render_svg
from .spectrum import (
    count_nodes,
    hash_to_potential,
    photo_brightness_profile,
    solve_radial,
    solve_schrodinger,
)
from .vcard import (  # noqa: F401  (_esc: legacy name)
    _esc,
    build_vcard,
    fold_vcard_line,
    prepare_photo_jpeg,
)

__version__ = "0.2.0"

__all__ = [
    "PHOTO_LADDER", "build_matrix", "build_vcard", "count_nodes", "decode_array",
    "decode_png", "fold_vcard_line", "generate", "generate_embed_photo",
    "hash_to_potential", "main", "photo_brightness_profile", "prepare_photo_jpeg",
    "protected_mask", "render_qr", "render_svg", "solve_radial",
    "solve_schrodinger",
]
