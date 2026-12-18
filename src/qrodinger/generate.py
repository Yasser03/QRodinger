"""The verified generation loops: render, decode, dial down until it scans.

Two modes: ``generate`` (standard vCard, level H, optional photo halftone)
and ``generate_embed_photo`` (photo inside the vCard PHOTO field).
Every saved image has been decoded back to the exact payload.
"""

import base64

from .decode import decode_png
from .decode import normalise as _norm
from .render import build_matrix, render_qr, render_svg
from .spectrum import hash_to_potential, photo_brightness_profile, solve_schrodinger
from .vcard import build_vcard, prepare_photo_jpeg

STRENGTHS = (1.0, 0.8, 0.6, 0.4, 0.2, 0.0)


def _print_fingerprint(vcard):
    alpha, b, mass = hash_to_potential(vcard)
    print(
        f"Cornell potential from SHA-256: alpha={alpha:.4f}, b={b:.4f}, "
        f"m1=m2={mass:.4f}"
    )
    return alpha, b, mass


def generate(
    vcard,
    photo_path=None,
    output="qrodinger_qr.png",
    state=2,
    colour=(0, 0, 0),
    svg_output=None,
):
    """Render ``vcard`` at the highest modulation depth that still decodes.

    Returns (ok, strength, energies). With ``svg_output`` the verified
    artwork is also written as a print-ready SVG with identical geometry
    (the photo halftone, if any, is raster-only and not included).
    """
    alpha, b, mass = _print_fingerprint(vcard)
    r_grid, density, energies = solve_schrodinger(alpha, b, mass, state=state)
    matrix, _version = build_matrix(vcard)

    print("Quantum fingerprint — bound-state energies (GeV):")
    for i, e in enumerate(energies[:5], 1):
        print(f"  E{i} = {e:.4f}")
    if photo_path:
        profile = photo_brightness_profile(photo_path)
        print(
            "Photo brightness profile (planned V(r) extension): "
            + ", ".join(f"{v:.2f}" for v in profile)
        )

    for strength in STRENGTHS:
        img = render_qr(matrix, r_grid, density, strength, photo_path, colour=colour)
        decoded = decode_png(img)
        if _norm(decoded) == _norm(vcard):
            img.save(output)
            if svg_output:
                with open(svg_output, "w", encoding="utf-8") as f:
                    f.write(render_svg(matrix, r_grid, density, strength, colour))
            print(f"Verification PASSED at modulation depth {strength:.0%} -> {output}")
            return True, strength, energies
        print(f"  decode failed at modulation depth {strength:.0%}, dialling down...")
    print("Verification FAILED — even a plain QR did not decode (unexpected).")
    return False, 0.0, energies



# (pixel size, JPEG quality) ladder, tried largest first. A QR code holds
# at most ~2.9 KB of bytes (version 40, level L), and base64 inflates the
# JPEG by 4/3, so the photo usually has to shrink well below the first rung.
PHOTO_LADDER = [
    (96, 50),
    (96, 40),
    (80, 40),
    (72, 35),
    (64, 40),
    (64, 30),
    (56, 30),
    (48, 30),
    (48, 25),
    (40, 25),
    (32, 25),
    (32, 20),
]


def generate_embed_photo(card_fields, photo_path, output="qrodinger_qr.png", state=2):
    """Build a vCard with an embedded PHOTO and render it, tuning the photo
    size/quality (and, if needed, the error-correction level and modulation
    depth) until OpenCV decodes the PNG back to the exact vCard.

    Returns (ok, info_dict). The halftone underlay is NOT used in this mode:
    the whole error-correction budget goes to the payload and the paint.
    """
    import qrcode.exceptions
    from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M

    for size, quality in PHOTO_LADDER:
        jpeg = prepare_photo_jpeg(photo_path, size, quality)
        b64 = base64.b64encode(jpeg).decode("ascii")
        vcard = build_vcard(photo_b64=b64, **card_fields)
        payload_bytes = len(vcard.encode("utf-8"))
        for ec, ec_name in ((ERROR_CORRECT_M, "M"), (ERROR_CORRECT_L, "L")):
            try:
                matrix, version = build_matrix(vcard, error_correction=ec)
            except (qrcode.exceptions.DataOverflowError, ValueError):
                print(
                    f"  photo {size}x{size} q{quality}: payload "
                    f"{payload_bytes} bytes overflows QR at level {ec_name}"
                )
                continue
            alpha, b, mass = _print_fingerprint(vcard)
            r_grid, density, energies = solve_schrodinger(alpha, b, mass, state=state)
            print(
                f"  photo {size}x{size} q{quality} (JPEG {len(jpeg)} B, "
                f"base64 {len(b64)} chars), payload {payload_bytes} bytes, "
                f"QR version {version}, EC level {ec_name}"
            )
            for strength in (0.6, 0.4, 0.2, 0.0):
                img = render_qr(matrix, r_grid, density, strength, None)
                if _norm(decode_png(img)) == _norm(vcard):
                    img.save(output)
                    print(
                        f"Verification PASSED at modulation depth "
                        f"{strength:.0%} -> {output}"
                    )
                    return True, {
                        "photo_size": size,
                        "photo_quality": quality,
                        "jpeg_bytes": len(jpeg),
                        "b64_chars": len(b64),
                        "payload_bytes": payload_bytes,
                        "version": version,
                        "ec_level": ec_name,
                        "strength": strength,
                        "energies": energies,
                        "vcard": vcard,
                    }
                print(
                    f"    decode failed at modulation depth "
                    f"{strength:.0%}, dialling down..."
                )
    print(
        "Verification FAILED — no photo configuration produced a QR that "
        "decoded back to the exact vCard."
    )
    return False, {}


