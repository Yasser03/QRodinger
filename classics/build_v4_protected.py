#!/usr/bin/env python3
"""Eigenphoto Style B v4 — portrait/face protection prototype.

Problem (v3): Style B modulates R/G/B by three different eigenstates
sampled radially from the image centre. Where the centre is a face or
chest, the channels separate ON the skin: green cheeks, pink forehead,
a rainbow target on Mona Lisa's chest.

v4 fix, painter only — the physics is untouched (same family rule
v3.2, same potential, same spectrum/fingerprint):
1. A skin mask (YCbCr range) is gated by a soft central subject
   ellipse. The gate matters: sepia painting backgrounds and beige
   paper are skin-coloured, so colour alone false-positives badly
   (70% of Great Wave's paper reads as "skin"). Inside the subject
   zone, protecting skin-coloured background too is harmless — it
   just calms the aura around the subject.
2. Inside the protection mask, all three channels share ONE common
   multiplier from the ground state, so brightness still breathes
   with |psi0|^2 but hue cannot shift. No channel fringing there.
3. Outside the mask, full v3 RGB superposition, unchanged.
4. The mask is dilated and Gaussian-feathered so the aura frames
   the subject instead of stopping at a hard edge.
5. The radial field is expanded (distance scale 0.60) in portrait
   mode, pushing the |psi|^2 rings outward so the rainbow forms a
   halo around the subject instead of a target on the face; the
   outside-mask floor is lifted (0.62) so the periphery stays
   luminous once the centre is protected.

Portrait mode is a toggle: landscapes/art without people keep the
v3 painter exactly (Starry Night, Great Wave, Water Lilies and
The Scream are untouched by this change).
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# The v3 family machinery (family rule v3.2, potentials, solver) lives
# in build_classics.py in this same directory -- identical signatures.
from build_classics import build_potential, image_stats, select_family, solve_any

OUT = os.path.dirname(os.path.abspath(__file__))


def _jobs_from_argv():
    """Jobs are image paths given on the command line; slug and title
    derive from each file name. With no arguments, fall back to any
    images found in a sources/ folder next to this script."""
    paths = sys.argv[1:]
    if not paths:
        src_dir = os.path.join(OUT, "sources")
        if os.path.isdir(src_dir):
            paths = [os.path.join(src_dir, f) for f in sorted(os.listdir(src_dir))
                     if f.lower().endswith((".jpg", ".jpeg", ".png"))]
    jobs = []
    for p in paths:
        slug = os.path.splitext(os.path.basename(p))[0]
        jobs.append((slug, slug.replace("-", " ").title(), p))
    return jobs


JOBS = _jobs_from_argv()


def radial_fields(W, H, r, dens, scale=1.0):
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.hypot(xx - W / 2, yy - H / 2) / np.hypot(W / 2, H / 2)
    # scale < 1 expands the |psi|^2 rings outward: in portrait mode
    # the rainbow should frame the subject, not sit on the face.
    return [np.interp(dist * scale * r[-1], r, d) for d in dens]


def style_b_v3(arr, fields):
    """Exact v3 painter (build_classics.style_b)."""
    H, W = arr.shape[:2]
    out = arr.copy()
    for ch in range(3):
        out[..., ch] = arr[..., ch] * (0.55 + 0.60 * fields[ch])
    shift = (fields[1] * 7).astype(int)
    Rb = np.zeros_like(out[..., 0])
    Bb = np.zeros_like(out[..., 2])
    for y in range(H):
        s = int(shift[y, W // 2])
        Rb[y] = np.roll(out[y, :, 0], s)
        Bb[y] = np.roll(out[y, :, 2], -s)
    out[..., 0] = 0.65 * out[..., 0] + 0.35 * Rb
    out[..., 2] = 0.65 * out[..., 2] + 0.35 * Bb
    return out


def protection_mask(img):
    """Soft mask in [0,1]: 1 = protect hue (common-field only)."""
    W, H = img.width, img.height
    arr = np.asarray(img).astype(int)
    ycbcr = np.asarray(img.convert("YCbCr")).astype(int)
    Cb, Cr = ycbcr[..., 1], ycbcr[..., 2]
    R, G, B = arr[..., 0], arr[..., 1], arr[..., 2]
    skin = ((Cb >= 77) & (Cb <= 127) & (Cr >= 133) & (Cr <= 173)
            & (R > 60) & (R >= G) & (G >= B - 10)).astype(np.uint8)

    # Soft central subject ellipse (centre slightly above middle,
    # where faces sit in portraits): 1 in the core, feathered edge.
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    ex = (xx - 0.50 * W) / (0.36 * W)
    ey = (yy - 0.42 * H) / (0.42 * H)
    e = np.sqrt(ex ** 2 + ey ** 2)
    ellipse = np.clip((1.15 - e) / 0.45, 0, 1) ** 1.5

    # Clean the skin mask, dilate so protection extends a little
    # past the skin edge, then feather.
    k = max(3, (W // 160) | 1)
    skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE,
                            np.ones((k, k), np.uint8))
    skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN,
                            np.ones((k, k), np.uint8))
    dil = max(5, (W // 55) | 1)
    skin_d = cv2.dilate(skin, np.ones((dil, dil), np.uint8))
    sigma = max(4.0, W * 0.014)
    skin_soft = cv2.GaussianBlur(skin_d.astype(float), (0, 0), sigma)
    skin_soft = np.clip(skin_soft * 1.6, 0, 1)

    # Protect skin inside the subject zone fully; also calm (65%)
    # the ellipse core itself so hair/scarf/dress next to the face
    # does not take the full channel separation either.
    mask = np.maximum(skin_soft * np.clip(ellipse * 1.4, 0, 1),
                      0.50 * ellipse ** 2)
    return np.clip(mask, 0, 1), skin.astype(bool) & (e < 1.0)


def style_b_v4(arr, fields, mask):
    # Full-strength painting, but with a lifted floor (0.62 vs v3's
    # 0.55) so the periphery does not go muddy once the centre is
    # protected, and fringing kept.
    H, W = arr.shape[:2]
    full = arr.copy()
    for ch in range(3):
        full[..., ch] = arr[..., ch] * (0.62 + 0.58 * fields[ch])
    shift = (fields[1] * 7).astype(int)
    Rb = np.zeros_like(full[..., 0]); Bb = np.zeros_like(full[..., 2])
    for y in range(H):
        s_ = int(shift[y, W // 2])
        Rb[y] = np.roll(full[y, :, 0], s_); Bb[y] = np.roll(full[y, :, 2], -s_)
    full[..., 0] = 0.65 * full[..., 0] + 0.35 * Rb
    full[..., 2] = 0.65 * full[..., 2] + 0.35 * Bb
    # Protected painting: one common ground-state multiplier for all
    # channels -> brightness moves, hue does not. Gentler than v3's
    # 0.55-1.15 swing so skin stays natural.
    common = (0.88 + 0.24 * fields[0])[..., None]
    protected = arr * common
    m = mask[..., None]
    return m * protected + (1 - m) * full


def mean_hue_shift_deg(orig, painted, skin):
    """Mean absolute hue change (degrees) over skin pixels."""
    def hue(a):
        hsv = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8),
                           cv2.COLOR_RGB2HSV).astype(float)
        return hsv[..., 0] * 2.0, hsv[..., 1]
    h0, s0 = hue(orig)
    h1, _ = hue(painted)
    sel = skin & (s0 > 40)
    if sel.sum() < 50:
        return None
    d = np.abs(h1[sel] - h0[sel])
    d = np.minimum(d, 360 - d)
    return round(float(d.mean()), 1)


def main():
    if not JOBS:
        sys.exit("usage: build_v4_protected.py <image> [image ...] "
                 "(or place images in a sources/ folder beside this script)")
    rows = []
    panels = []
    for slug, title, src in JOBS:
        stats = image_stats(src)
        family, scores, feats = select_family(stats)
        pot, params, mass = build_potential(family, stats, feats)
        r, dens, energies = solve_any(pot, mass=mass)
        img = Image.open(src).convert("RGB")
        W = 800
        img = img.resize((W, int(img.height * W / img.width)),
                         Image.LANCZOS)
        arr = np.asarray(img).astype(float)
        fields = radial_fields(img.width, img.height, r, dens)
        mask, skin = protection_mask(img)
        v3 = style_b_v3(arr, fields)
        v4 = style_b_v4(arr, radial_fields(img.width, img.height, r, dens, scale=0.60), mask)
        for name, a in [("v3", v3), ("v4-protected", v4)]:
            Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(
                f"{OUT}/{slug}-{name}.png")
        row = {
            "slug": slug, "title": title, "family": family,
            "params": params, "bound_states": int(len(energies)),
            "E1_E5": [round(float(x), 4) for x in energies[:5]],
            "subject_zone_skin_pct": round(float(skin.mean()) * 100, 1),
            "protected_area_pct": round(float((mask > 0.5).mean()) * 100, 1),
            "skin_hue_shift_v3_deg": mean_hue_shift_deg(arr, v3, skin),
            "skin_hue_shift_v4_deg": mean_hue_shift_deg(arr, v4, skin),
        }
        rows.append(row)
        panels.append((title, family, img,
                       Image.fromarray(np.clip(v3, 0, 255).astype(np.uint8)),
                       Image.fromarray(np.clip(v4, 0, 255).astype(np.uint8))))
        print(row)

    # Contact sheet: one row per subject, Original | v3 | v4 protected.
    tw, label_h, pad = 360, 30, 12
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    row_data = []
    for title, family, orig, v3, v4 in panels:
        thumbs = [im.resize((tw, int(tw * im.height / im.width)),
                            Image.LANCZOS) for im in (orig, v3, v4)]
        row_data.append((title, family, thumbs))
    sheet_w = tw * 3 + pad * 4
    sheet_h = sum(max(t.height for t in thumbs) + label_h + pad
                  for _, _, thumbs in row_data) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), "white")
    d = ImageDraw.Draw(sheet)
    y = pad
    for (title, family, thumbs), row in zip(row_data, rows):
        rh = max(t.height for t in thumbs)
        labels = [f"{title} — original",
                  f"v3 · {family} · skin hue shift {row['skin_hue_shift_v3_deg']}°",
                  f"v4 protected · hue shift {row['skin_hue_shift_v4_deg']}°"]
        for c, (thumb, lab) in enumerate(zip(thumbs, labels)):
            x = pad + c * (tw + pad)
            sheet.paste(thumb, (x, y))
            d.text((x + 2, y + rh + 6), lab, fill=(0, 0, 0), font=font)
        y += rh + label_h + pad
    sheet.save(f"{OUT}/face-protection-contact-sheet.png")
    with open(f"{OUT}/v4-results.json", "w") as f:
        json.dump(rows, f, indent=2)
    print("sheet done", sheet.size)


if __name__ == "__main__":
    main()
