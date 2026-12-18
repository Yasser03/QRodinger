"""QR matrix construction and |psi|^2-modulated rendering (PNG and SVG)."""

import numpy as np
from PIL import Image, ImageDraw, ImageOps

QUIET = 4  # quiet-zone width, in modules
MAX_SHRINK = 0.55  # module shrink at strength 1 where |psi|^2 = 0
MIN_FRAC = 0.35  # modules never drawn smaller than this fraction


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


def module_fractions(matrix, r_grid, density, strength):
    """Yield (row, col, frac) for every dark module: the fraction of the
    cell its square occupies. Protected modules (and strength 0) are 1.0.

    The geometry is shared by the PNG and SVG renderers so both formats
    carry exactly the same artwork.
    """
    n = len(matrix)
    protected = protected_mask(n)
    centre = (n - 1) / 2.0
    max_dist = np.hypot(centre, centre)
    rmax = float(r_grid[-1])
    for r in range(n):
        for c in range(n):
            if not matrix[r][c]:
                continue
            if protected[r, c] or strength == 0:
                yield r, c, None
                continue
            dist = np.hypot(r - centre, c - centre) / max_dist  # [0, 1]
            w = float(np.interp(dist * rmax, r_grid, density))  # |psi|^2
            frac = 1.0 - strength * MAX_SHRINK * (1.0 - w)
            yield r, c, max(frac, MIN_FRAC)


def render_qr(
    matrix, r_grid, density, strength, photo_path=None, cell=24, colour=(0, 0, 0)
):
    """Draw the QR matrix as a PIL image.

    strength in [0, 1] scales BOTH the |psi|^2 module-size modulation and
    the photo-halftone alpha, so the verification loop can trade art for
    robustness with a single knob. strength = 0 renders a plain QR code.
    ``colour`` is the module colour (RGB); dark colours scan best.
    """
    n = len(matrix)
    quiet = QUIET
    size = (n + 2 * quiet) * cell
    img = Image.new("RGB", (size, size), "white")
    draw = ImageDraw.Draw(img, "RGBA")
    fill = (*colour, 255)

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
    for r, c, frac in module_fractions(matrix, r_grid, density, strength):
        x = (c + quiet) * cell
        y = (r + quiet) * cell
        if frac is None:
            draw.rectangle([x, y, x + cell - 1, y + cell - 1], fill=fill)
            continue
        side = cell * frac
        off = (cell - side) / 2.0
        draw.rectangle(
            [x + off, y + off, x + off + side - 1, y + off + side - 1], fill=fill
        )
    return img


def render_svg(matrix, r_grid, density, strength, colour=(0, 0, 0)):
    """The same artwork as ``render_qr`` (no photo underlay) as an SVG
    string in module units — resolution-free for print. Use the strength
    that passed raster verification; the geometry is identical."""
    n = len(matrix)
    size = n + 2 * QUIET
    hexcol = "#{:02x}{:02x}{:02x}".format(*colour)
    rects = []
    for r, c, frac in module_fractions(matrix, r_grid, density, strength):
        frac = 1.0 if frac is None else frac
        off = (1.0 - frac) / 2.0
        rects.append(
            f'<rect x="{c + QUIET + off:.4f}" y="{r + QUIET + off:.4f}" '
            f'width="{frac:.4f}" height="{frac:.4f}"/>'
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'shape-rendering="crispEdges">\n'
        f'<rect width="{size}" height="{size}" fill="#ffffff"/>\n'
        f'<g fill="{hexcol}">\n' + "\n".join(rects) + "\n</g>\n</svg>\n"
    )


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


