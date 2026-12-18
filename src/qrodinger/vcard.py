"""vCard 3.0 construction: escaping, octet-safe folding, embedded photos."""

import io

from PIL import Image, ImageOps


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


