#!/usr/bin/env python3
"""
QRödinger — a QR code painted by a wavefunction.

The payload is a perfectly standard vCard QR code (error-correction level H).
The *styling* is quantum: the vCard text is hashed (SHA-256), the hash sets
the parameters of a Cornell potential, and the 1D radial Schrödinger equation
for that potential is solved with the `pipeschrod` library. The probability
density |psi(r)|^2 of one bound state — by default the 2nd excited state,
whose two radial nodes paint a bold ring (and which proved the most robust
in stress tests) — modulates the drawn size of the QR modules as a function
of their distance from the QR centre: the code literally ripples with the
wavefunction of its own contents. Other states can be chosen with --state.

Level-H error correction tolerates ~30% module damage, and that budget is
what pays for the art. Every render is verified by decoding it back with
OpenCV; if it does not scan, the modulation is dialled down and re-rendered,
falling back to a plain QR code if necessary.

Usage:
    uv run qrodinger --name "Yasser Mustafa" --email "me@example.com" \
        --photo photo.jpg --output my_qr.png

    # Embed the photo inside the vCard itself (PHOTO field), so it travels
    # with the saved contact instead of only decorating the image:
    uv run qrodinger --embed-photo photo.jpg --output my_qr.png
"""

import argparse
import base64
import hashlib
import io
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageOps

# --------------------------------------------------------------------------
# 1. vCard construction
# --------------------------------------------------------------------------


def _esc(text: str) -> str:
    """Escape a value for vCard 3.0."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return (
        text.replace("\\", "\\\\")
        .replace(",", "\\,")
        .replace(";", "\\;")
        .replace("\n", "\\n")
    )


def fold_vcard_line(line, limit=75):
    """Fold a logical vCard line at an octet-safe boundary."""
    if len(line.encode("utf-8")) <= limit:
        return [line]

    def take(text, budget):
        out = []
        octets = 0
        for char in text:
            size = len(char.encode("utf-8"))
            if out and octets + size > budget:
                break
            if not out and octets + size > budget:
                break
            out.append(char)
            octets += size
        return "".join(out)

    out = []
    rest = line
    budget = limit
    while rest:
        chunk = take(rest, budget)
        if not chunk:
            return [line]
        if out:
            out.append(" " + chunk)
        else:
            out.append(chunk)
        rest = rest[len(chunk) :]
        budget = limit - 1
    return out


def prepare_photo_jpeg(photo_path, size, quality):
    """Centre-crop the photo to a square, downscale to ``size`` x ``size``
    and re-encode as JPEG bytes at the given quality — small enough that its
    base64 form has a chance of fitting inside a QR code."""
    img = Image.open(photo_path).convert("RGB")
    img = ImageOps.fit(img, (size, size), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue()


def build_vcard(
    name="",
    title="",
    org="",
    email="",
    url="",
    location="",
    phone="",
    photo_b64=None,
):
    """Build a vCard 3.0 string from business-card fields.

    If ``photo_b64`` (base64 of a JPEG) is given, it is embedded as a
    standard ``PHOTO;ENCODING=b;TYPE=JPEG:`` property, folded at 75 octets,
    so the picture travels with the contact when it is saved.
    """
    lines = ["BEGIN:VCARD", "VERSION:3.0"]
    if name:
        parts = name.rsplit(" ", 1)
        family = parts[1] if len(parts) == 2 else ""
        given = parts[0] if len(parts) == 2 else name
        lines.append(f"N:{_esc(family)};{_esc(given)};;;")
        lines.append(f"FN:{_esc(name)}")
    if photo_b64:
        lines.extend(fold_vcard_line(f"PHOTO;ENCODING=b;TYPE=JPEG:{photo_b64}"))
    if title:
        lines.append(f"TITLE:{_esc(title)}")
    if org:
        lines.append(f"ORG:{_esc(org)}")
    if email:
        lines.append(f"EMAIL;TYPE=WORK:{_esc(email)}")
    if phone:
        lines.append(f"TEL;TYPE=CELL:{_esc(phone)}")
    if url:
        lines.append(f"URL:{_esc(url)}")
    if location:
        lines.append(f"ADR;TYPE=WORK:;;{_esc(location)};;;;")
    lines.append("END:VCARD")
    return "\r\n".join(
        physical_line for line in lines for physical_line in fold_vcard_line(line)
    )


# --------------------------------------------------------------------------
# 2. Quantum fingerprint: text -> potential -> spectrum + wavefunction
# --------------------------------------------------------------------------


def hash_to_potential(vcard: str):
    """Deterministically derive Cornell-potential parameters from the text.

    SHA-256 bytes are mapped into physically sane ranges so every distinct
    card gets a distinct (but always bound-state-supporting) quantum system.
    """
    d = hashlib.sha256(vcard.encode("utf-8")).digest()
    u = lambda i: int.from_bytes(d[i : i + 2], "big") / 65535.0  # uniform [0,1]
    alpha = 0.30 + 0.40 * u(0)  # strong coupling      in [0.30, 0.70]
    b = 0.10 + 0.15 * u(2)  # string tension       in [0.10, 0.25]
    mass = 1.00 + 4.00 * u(4)  # quark masses m1 = m2 in [1.0, 5.0]
    return alpha, b, mass


def solve_schrodinger(alpha, b, mass, n_grid=200, rmax=20.0, state=0):
    """Solve the radial Schrödinger equation with pipeschrod (FGH solver).

    ``state`` selects the bound state whose |psi(r)|^2 paints the modules:
    0 is the nodeless ground state; excited states (1, 2, ...) have radial
    nodes, so the modules shrink in rings where the density vanishes.

    Returns (r_grid, |psi_state(r)|^2 normalised to peak 1, bound energies).
    """
    from pipeschrod import PipeSchrod
    from pipeschrod.steps import Cornell, Grid, Solve

    pipe = (
        PipeSchrod(m1=mass, m2=mass)
        >> Cornell(alpha=alpha, b=b)
        >> Grid(N=n_grid, rmax=rmax)
        >> Solve("FGH")
    )
    res = pipe.result
    if not 0 <= state < len(res.bound_psi):
        raise ValueError(
            f"state={state} but this potential has "
            f"{len(res.bound_psi)} bound states (0..{len(res.bound_psi) - 1})"
        )
    r = np.asarray(res.r, dtype=float)
    psi = np.asarray(res.bound_psi[state], dtype=float)
    density = psi**2
    density /= density.max()
    energies = np.asarray(res.bound_energies, dtype=float)
    return r, density, energies


def photo_brightness_profile(photo_path, bands=16):
    """Average brightness per horizontal band of the photo, smoothed.

    NOTE (planned extension): this profile is the natural candidate for a
    data-driven potential V(r) — 'your face as a potential well'. In this
    prototype the solver input is the hash-derived Cornell potential and the
    photo is used only for the halftone overlay, but the profile is computed
    and reported so the extension has a concrete starting point.
    """
    if bands < 1:
        raise ValueError("bands must be a positive integer")

    img = Image.open(photo_path).convert("L")
    arr = np.asarray(img, dtype=float) / 255.0
    if arr.shape[0] < bands:
        profile = np.array([arr.mean()])
    else:
        profile = np.array([band.mean() for band in np.array_split(arr, bands, axis=0)])
    # light smoothing (3-point moving average)
    kernel = np.array([0.25, 0.5, 0.25])
    padded = np.pad(profile, 1, mode="edge")
    return np.convolve(padded, kernel, mode="valid")


# --------------------------------------------------------------------------
# 3. Artistic QR rendering
# --------------------------------------------------------------------------


def protected_mask(n):
    """Modules that must never be modulated: finder patterns (+ separators
    and format info), alignment patterns, version information, the dark
    module, and the horizontal/vertical timing patterns."""
    import qrcode.util

    version = (n - 17) // 4
    if version < 1 or 17 + 4 * version != n:
        raise ValueError(f"invalid QR matrix size: {n}")

    mask = np.zeros((n, n), dtype=bool)
    mask[:9, :9] = True
    mask[:9, n - 8 :] = True
    mask[n - 8 :, :9] = True
    mask[6, :] = True
    mask[:, 6] = True

    alignment_positions = qrcode.util.pattern_position(version)
    last = len(alignment_positions) - 1
    for row_index, row in enumerate(alignment_positions):
        for col_index, col in enumerate(alignment_positions):
            if (row_index, col_index) in ((0, 0), (0, last), (last, 0)):
                continue
            mask[row - 2 : row + 3, col - 2 : col + 3] = True

    if version >= 7:
        mask[:6, n - 11 : n - 8] = True
        mask[n - 11 : n - 8, :6] = True

    mask[4 * version + 9, 8] = True
    return mask


def render_qr(matrix, r_grid, density, strength, photo_path=None, cell=24):
    """Draw the QR matrix as a PIL image.

    strength in [0, 1] scales BOTH the |psi|^2 module-size modulation and
    the photo-halftone alpha, so the verification loop can trade art for
    robustness with a single knob. strength = 0 renders a plain QR code.
    """
    import qrcode  # noqa: F401  (kept close to rendering for clarity)

    n = len(matrix)
    quiet = 4  # quiet-zone width, in modules
    size = (n + 2 * quiet) * cell
    img = Image.new("RGB", (size, size), "white")
    draw = ImageDraw.Draw(img, "RGBA")

    # --- optional photo halftone underlay (central area, low alpha) -------
    if photo_path and strength > 0:
        photo = ImageOps.autocontrast(Image.open(photo_path).convert("L"))
        side = int(n * cell * 0.46)  # central ~46% box
        photo = photo.resize((side, side))
        # Floyd–Steinberg dither -> classic halftone feel
        halftone = photo.convert("1").convert("L")
        # soften to greys again so it sits quietly under the modules
        halftone = halftone.point(lambda v: 90 + int(v * 0.65))
        overlay = Image.new("RGB", (side, side), "white")
        overlay = Image.composite(
            Image.new("RGB", (side, side), (70, 70, 90)), overlay, halftone
        )
        x0 = (size - side) // 2
        img.paste(overlay, (x0, x0), Image.new("L", (side, side), int(70 * strength)))

    # --- modules -----------------------------------------------------------
    protected = protected_mask(n)
    centre = (n - 1) / 2.0
    max_dist = np.hypot(centre, centre)
    rmax = float(r_grid[-1])
    max_shrink = 0.55  # at strength 1, |psi|^2 = 0

    for r in range(n):
        for c in range(n):
            if not matrix[r][c]:
                continue
            x = (c + quiet) * cell
            y = (r + quiet) * cell
            if protected[r, c] or strength == 0:
                draw.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(0, 0, 0, 255))
                continue
            dist = np.hypot(r - centre, c - centre) / max_dist  # [0, 1]
            w = float(np.interp(dist * rmax, r_grid, density))  # |psi|^2
            frac = 1.0 - strength * max_shrink * (1.0 - w)
            frac = max(frac, 0.35)
            side = cell * frac
            off = (cell - side) / 2.0
            draw.rectangle(
                [x + off, y + off, x + off + side - 1, y + off + side - 1],
                fill=(0, 0, 0, 255),
            )
    return img


def build_matrix(vcard: str, error_correction=None):
    """Build the QR module matrix for the payload. Returns (matrix, version).
    Raises qrcode.exceptions.DataOverflowError if the payload cannot fit in
    a version-40 code at the requested error-correction level."""
    import qrcode
    from qrcode.constants import ERROR_CORRECT_H

    level = ERROR_CORRECT_H if error_correction is None else error_correction
    qr = qrcode.QRCode(error_correction=level, border=0)
    qr.add_data(vcard)
    qr.make(fit=True)
    return qr.get_matrix(), qr.version


# --------------------------------------------------------------------------
# 4. Verification loop
# --------------------------------------------------------------------------


def decode_png(img):
    """Decode a rendered QR image with OpenCV; return the text or None."""
    import cv2

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    arr = cv2.imdecode(np.frombuffer(buf.getvalue(), dtype=np.uint8), cv2.IMREAD_COLOR)
    if arr is None:
        return None
    text, _, _ = cv2.QRCodeDetector().detectAndDecode(arr)
    if not text:
        # The Aruco-based detector is noticeably better on very dense
        # (high-version) codes, which embedded-photo payloads produce.
        try:
            text, _, _ = cv2.QRCodeDetectorAruco().detectAndDecode(arr)
        except cv2.error:
            pass
    return text or None


def _norm(text):
    return text.replace("\r\n", "\n").strip() if text else None


def generate(vcard, photo_path=None, output="qrodinger_qr.png", state=2):
    alpha, b, mass = hash_to_potential(vcard)
    r_grid, density, energies = solve_schrodinger(alpha, b, mass, state=state)
    matrix, _version = build_matrix(vcard)

    print(
        f"Cornell potential from SHA-256: alpha={alpha:.4f}, b={b:.4f}, "
        f"m1=m2={mass:.4f}"
    )
    print("Quantum fingerprint — bound-state energies (GeV):")
    for i, e in enumerate(energies[:5], 1):
        print(f"  E{i} = {e:.4f}")
    if photo_path:
        profile = photo_brightness_profile(photo_path)
        print(
            "Photo brightness profile (planned V(r) extension): "
            + ", ".join(f"{v:.2f}" for v in profile)
        )

    for strength in (1.0, 0.8, 0.6, 0.4, 0.2, 0.0):
        img = render_qr(matrix, r_grid, density, strength, photo_path)
        decoded = decode_png(img)
        if _norm(decoded) == _norm(vcard):
            img.save(output)
            print(f"Verification PASSED at modulation depth {strength:.0%} -> {output}")
            return True, strength, energies
        print(f"  decode failed at modulation depth {strength:.0%}, dialling down...")
    print("Verification FAILED — even a plain QR did not decode (unexpected).")
    return False, 0.0, energies


# --------------------------------------------------------------------------
# 5. Embedded-photo mode: the picture inside the vCard PHOTO field
# --------------------------------------------------------------------------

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


def _print_fingerprint(vcard):
    alpha, b, mass = hash_to_potential(vcard)
    print(
        f"Cornell potential from SHA-256: alpha={alpha:.4f}, b={b:.4f}, "
        f"m1=m2={mass:.4f}"
    )
    return alpha, b, mass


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


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def main(argv=None):
    p = argparse.ArgumentParser(
        description="QRödinger — a QR code painted by a wavefunction."
    )
    p.add_argument("--name", default="")
    p.add_argument("--title", default="")
    p.add_argument("--org", default="")
    p.add_argument("--email", default="")
    p.add_argument("--phone", default="", help="mobile phone number")
    p.add_argument("--url", default="")
    p.add_argument("--location", default="")
    p.add_argument(
        "--photo", default=None, help="optional photo for the halftone centre overlay"
    )
    p.add_argument(
        "--embed-photo",
        default=None,
        metavar="PATH",
        help="embed this photo inside the vCard PHOTO field so "
        "it is saved with the contact (halftone overlay is "
        "disabled in this mode; error correction drops to "
        "M or L and the photo is shrunk until it fits)",
    )
    p.add_argument(
        "--state",
        type=int,
        default=2,
        help="bound state whose |psi|^2 paints the modules "
        "(2 = 2nd excited state, the default — bold nodal "
        "ring, best stress-test robustness; 0 = ground "
        "state; 1, 3, ... = other excited states)",
    )
    p.add_argument("--output", default="qrodinger_qr.png")
    args = p.parse_args(argv)

    if args.embed_photo:
        card = {
            "name": args.name,
            "title": args.title,
            "org": args.org,
            "email": args.email,
            "phone": args.phone,
            "url": args.url,
            "location": args.location,
        }
        ok, _info = generate_embed_photo(
            card, args.embed_photo, args.output, state=args.state
        )
        return 0 if ok else 1

    vcard = build_vcard(
        name=args.name,
        title=args.title,
        org=args.org,
        email=args.email,
        phone=args.phone,
        url=args.url,
        location=args.location,
    )
    ok, _, _ = generate(vcard, args.photo, args.output, state=args.state)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
