"""Luminous in motion: loops and reveals of the time-dependent styles.

Every frame is the physics at a later moment, never a decorative effect:

- ``mandala``       the superposition evolves for one full period (its
                    energies are integers, so t = 2 pi returns exactly to
                    t = 0): a perfect loop.
- ``quasicrystal``  the stationary state's phase advances; density lines
                    stay still while the phase lines flow (period pi): a
                    perfect loop.
- ``trails``        the de Broglie-Bohm trajectories grow as the packets
                    collide, then hold.
- ``wavefront``     the matter wave sweeps across the photo, drawing the
                    portrait as it goes, then holds.
- ``ribbons``       the wavepacket's time slices build up, then hold.

Videos are H.264 MP4 (yuv420p, faststart) through ffmpeg when it is on the
PATH, which is what social platforms expect; otherwise OpenCV's MPEG-4.
``reel`` cuts several clips into one vertical 1080x1920 video with captions.
"""

import collections
import shutil
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .luminous import NEEDS_PHOTO, render

LOOPS = {"mandala": ("t", 2 * np.pi), "quasicrystal": ("theta0", np.pi)}
REVEALS = {"trails", "wavefront", "ribbons"}
MOTION_STYLES = sorted(set(LOOPS) | REVEALS)

TITLES = {
    "wavefront": ("Wavefront Portrait", "made from your photo"),
    "mandala": ("Quantum Mandala", "made from your names and date"),
    "trails": ("Light Trails", "made from your name"),
    "quasicrystal": ("Quasicrystal", "made from your words"),
    "ribbons": ("Wave Ribbons", "made from your name"),
}


def _ease(x):
    x = float(np.clip(x, 0, 1))
    return x * x * (3 - 2 * x)


def clip_frames(style, seed, size=1080, fps=30, seconds=None, palette=None,
                photo=None, hold=None):
    """Yield PIL frames for one style's loop or reveal."""
    if style in NEEDS_PHOTO and photo is None:
        raise ValueError(f"{style} needs a photo")
    kw = {"size": size, "palette": palette, "photo": photo}
    if style in LOOPS:
        name, period = LOOPS[style]
        seconds = seconds or 10.0
        n = round(seconds * fps)
        if style == "quasicrystal":  # the moving part is the phase: show it
            kw["phase_weight"] = 0.9
        _, p0 = render(style, seed, **kw)
        ref = p0["exposure_ref"]
        start = p0.get("t", 0.0) if name == "t" else 0.0
        for i in range(n):  # endpoint excluded: frame n would equal frame 0
            img, _ = render(style, seed, **kw, **{name: start + period * i / n},
                            ref=ref)
            yield img
        return
    if style in REVEALS:
        seconds = seconds or 7.0
        hold = 2.0 if hold is None else hold
        final, p1 = render(style, seed, reveal=1.0, **kw)
        ref = p1["exposure_ref"]
        n = round(seconds * fps)
        for i in range(n):
            img, _ = render(style, seed, reveal=_ease((i + 1) / n), ref=ref, **kw)
            yield img
        for _ in range(round(hold * fps)):
            yield final
        return
    raise ValueError(f"{style} has no motion; choose from {MOTION_STYLES}")


# --------------------------------------------------------------------------
# Captions and layout
# --------------------------------------------------------------------------


def _font(px, bold=True):
    names = (["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "arialbd.ttf"] if bold
             else ["DejaVuSans.ttf", "LiberationSans-Regular.ttf", "arial.ttf"])
    for n in names:
        try:
            return ImageFont.truetype(n, px)
        except OSError:
            continue
    return ImageFont.load_default()


def brand_square(img, mark="QRödinger"):
    """A quiet brand mark in the corner of a square frame."""
    img = img.copy()
    d = ImageDraw.Draw(img, "RGBA")
    f = _font(max(14, img.width // 40))
    w = d.textlength(mark, font=f)
    d.text((img.width - w - img.width * 0.03, img.height - f.size * 1.9), mark,
           font=f, fill=(255, 255, 255, 150))
    return img


def vertical(img, title, subtitle, top="QRödinger",
             tagline="Art computed from Schrödinger's equation", W=1080, H=1920):
    """Square art centred on a 1080x1920 canvas with captions above/below."""
    canvas = Image.new("RGB", (W, H), (6, 6, 8))
    art = img.resize((W, W), Image.LANCZOS) if img.size != (W, W) else img
    y0 = (H - W) // 2
    canvas.paste(art, (0, y0))
    d = ImageDraw.Draw(canvas)

    def centred(text, y, font, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)

    centred(top, y0 - 290, _font(84), (243, 241, 238))
    centred(tagline, y0 - 170, _font(38, bold=False), (167, 165, 173))
    centred(title, y0 + W + 70, _font(64), (255, 91, 58))
    centred(subtitle, y0 + W + 160, _font(40, bold=False), (217, 214, 210))
    return canvas


def end_card(W=1080, H=1920, lines=("Yours alone.", "Made from your photo,",
                                    "your name or your date.", "Link in bio")):
    canvas = Image.new("RGB", (W, H), (6, 6, 8))
    d = ImageDraw.Draw(canvas)
    sizes = (96, 52, 52, 56)
    fills = ((243, 241, 238), (217, 214, 210), (217, 214, 210), (255, 91, 58))
    y = H * 0.36
    for text, px, fill in zip(lines, sizes, fills):
        f = _font(px, bold=px > 60 or text == lines[-1])
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
        y += px * 1.6 + (40 if text == lines[0] else 0)
    f = _font(84)
    d.text(((W - d.textlength("QRödinger", font=f)) / 2, H * 0.16), "QRödinger",
           font=f, fill=(243, 241, 238))
    return canvas


# --------------------------------------------------------------------------
# Encoding
# --------------------------------------------------------------------------


def encode(frames, path, fps=30):
    """Write frames (PIL images, all one size) to an MP4. Returns the count."""
    it = iter(frames)
    first = next(it)
    w, h = first.size
    count = 0
    ff = shutil.which("ffmpeg")
    if ff:
        cmd = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
               "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "slow",
               "-movflags", "+faststart", str(path)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            for frame in _chain(first, it):
                proc.stdin.write(np.asarray(frame.convert("RGB")).tobytes())
                count += 1
        finally:
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError("ffmpeg failed")
        return count
    import cv2

    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    for frame in _chain(first, it):
        vw.write(cv2.cvtColor(np.asarray(frame.convert("RGB")), cv2.COLOR_RGB2BGR))
        count += 1
    vw.release()
    return count


def _chain(first, rest):
    yield first
    yield from rest


def crossfade(clips, fps=30, fade=0.5):
    """Join frame generators with a crossfade of ``fade`` seconds."""
    k = max(1, round(fade * fps))
    held = collections.deque()
    for c, clip in enumerate(clips):
        incoming = iter(clip)
        if c > 0:
            for i in range(len(held)):
                nxt = next(incoming, None)
                if nxt is None:
                    break
                a = (i + 1) / (len(held) + 1)
                yield Image.blend(held.popleft(), nxt, a)
            held.clear()
        for frame in incoming:
            held.append(frame)
            if len(held) > k:
                yield held.popleft()
    yield from held


def make_clip(style, seed, path, size=1080, fps=30, palette=None, photo=None,
              seconds=None, brand=True):
    frames = clip_frames(style, seed, size, fps, seconds, palette, photo)
    if brand:
        frames = (brand_square(f) for f in frames)
    return encode(frames, path, fps)


def make_reel(shots, path, fps=30):
    """shots: list of (style, seed, photo, palette, seconds). Vertical reel
    with a caption per shot and an end card."""
    def shot(style, seed, photo, palette, seconds):
        title, sub = TITLES[style]
        hold = 1.0 if style in REVEALS else None
        for f in clip_frames(style, seed, 1080, fps, seconds, palette, photo, hold=hold):
            yield vertical(f, title, sub)

    clips = [shot(*s) for s in shots]
    card = end_card()
    clips.append(card for _ in range(int(2.5 * fps)))
    return encode(crossfade(clips, fps), path, fps)


def main(argv=None):
    import argparse
    import os

    ap = argparse.ArgumentParser(description="QRödinger Luminous videos")
    ap.add_argument("style", choices=MOTION_STYLES)
    ap.add_argument("--seed", help="a name or message (default: the photo's bytes)")
    ap.add_argument("--photo")
    ap.add_argument("--palette")
    ap.add_argument("--size", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--vertical", action="store_true",
                    help="1080x1920 with captions (Reels, TikTok, Shorts)")
    ap.add_argument("--out", default="video.mp4")
    args = ap.parse_args(argv)
    if args.seed is None and args.photo is None:
        ap.error("give --seed or --photo")
    if args.seed is not None:
        seed = args.seed
    else:
        with open(args.photo, "rb") as f:
            seed = f.read()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    if args.vertical:
        n = make_reel([(args.style, seed, args.photo, args.palette, args.seconds)],
                      args.out, args.fps)
    else:
        n = make_clip(args.style, seed, args.out, args.size, args.fps, args.palette,
                      args.photo, args.seconds)
    print(f"{args.out}: {n} frames at {args.fps} fps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
