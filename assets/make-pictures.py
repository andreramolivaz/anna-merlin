# -*- coding: utf-8 -*-
"""
Every picture of the site, from Anna's own files.

`originals.json` says which file of her Drive each picture is, and which part
of it is shown. This opens them and writes what the pages serve:

    assets/img/<name>.jpg or .webp       for a browser too old for AVIF
    assets/img/<name>-sm.*               the same, small
    assets/img/r/<name>-<width>.avif     what everybody else gets
    assets/img/r/<name>-poster.webp      the still a film starts from, out of
                                         assets/img/<name>-poster.jpg

    python3 assets/make-pictures.py <folder of originals>                  what is missing
    python3 assets/make-pictures.py <folder of originals> --all            everything again
    python3 assets/make-pictures.py <folder of originals> tilt-08 --all    only this one, again

Always from the file she drew or photographed, never from a picture pasted
into a Google document: those have been cut down to 2048 pixels by picking one
in five and dropping the rest, and a line one pixel wide comes out as dashes.

The widths, and why these. A screen draws two or three pixels where a page
says one, and a drawing is only as sharp as its thinnest line:

  plate   780, 1280   the column of a phone is 361 css px, 1083 real ones;
                      one of a pair on a laptop is about 1270
          2600        alone across the page on a laptop: 1288 css px, twice
          near        close up (closer.js), never on the page itself: enough
                      for the height of a phone at three pixels each, or for
                      1.7 times the width of the page on a laptop. Only where
                      2600 is not already enough
  cover   400, 640, 1000    a third of the page, on a phone and on a laptop
  w-      560, 840, 1200    the field on the home page, from the narrow ones on
                            a phone to the wide ones on a large screen
          2400              one of them opened
"""
from PIL import Image, ImageCms, ImageOps
from multiprocessing import Pool
import cv2
import io
import json
import numpy as np
import os
import sys

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
OUT = os.path.join(IMG, "r")
PAPER = (239, 238, 236)           # --paper, #EFEEEC
SRGB = ImageCms.createProfile("sRGB")

STEPS = {"cover": (400, 640, 1000), "w-": (560, 840, 1200, 2400), "plate": (780, 1280, 2600)}
OLD = {"cover": (1000, 500), "w-": (1100, 560), "plate": (1700, 850)}


def family(stem):
    return "cover" if stem.startswith("cover") else "w-" if stem.startswith("w-") else "plate"


# ------------------------------------------------------------ opening a file

def opened(path):
    """In sRGB whatever it was saved in — several of the sheets are CMYK — and
    with its transparency if it really has any: a token alpha channel, with
    nothing behind it, is not one."""
    im = Image.open(path)
    icc = im.info.get("icc_profile")
    if im.getexif().get(274, 1) != 1:          # a phone lays the picture on its side
        im = ImageOps.exif_transpose(im)
    if im.mode == "P":
        im = im.convert("RGBA" if "transparency" in im.info else "RGB")
    alpha = im.getchannel("A") if "A" in im.getbands() else None
    if alpha is not None:
        im = im.convert("RGB")
    if icc:
        try:
            im = ImageCms.profileToProfile(
                im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB",
                renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,
                flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
        except ImageCms.PyCMSError:
            pass
    im = im.convert("RGB")
    if alpha is not None:
        see = np.asarray(alpha)
        if (see < 250).mean() > .005:
            im.putalpha(alpha)
        elif see.min() < 255:
            white = Image.new("RGB", im.size, "white")
            white.paste(im, mask=alpha)
            im = white
    return im


def part(im, box):
    """The part of it that is shown. A box may start outside the sheet: then
    the sheet goes on, white."""
    x, y, w, h = box
    if x >= 0 and y >= 0 and x + w <= im.width and y + h <= im.height:
        return im.crop((x, y, x + w, y + h))
    out = Image.new(im.mode, (w, h), ((255,) * 3 if im.getpixel((0, 0))[:3] != PAPER else PAPER)
                    + (0,) * (len(im.getbands()) - 3))
    out.paste(im, (-x, -y))
    return out


def sheet_of(a):
    """The commonest pale tone, not the border: some drawings run off the edge."""
    f = a.reshape(-1, 3)
    f = f[::max(1, len(f) // 3000000)]
    pale = f[f.mean(1) > 200]
    if len(pale) < len(f) * .05:
        return None
    return np.array([np.bincount(pale[:, c], minlength=256)[200:].argmax() + 200
                     for c in range(3)], float)


def on_paper(im, sheet=None):
    """A white sheet is laid on the colour of the page; anything else is left
    as it is. A render with a pale sky is not a sheet: below 240 nothing is
    touched.

    A sketch that was photographed has no one white: the paper is a little
    grey, and around it the scan goes on in pure white. For those (`"sheet":
    "scan"`) the tone of the paper itself is what becomes the page, and
    whatever is lighter becomes the page too."""
    if "A" in im.getbands():
        return im
    a = np.array(im)
    if sheet == "scan":
        f = a.reshape(-1, 3)[::7]
        f = f[(f.min(1) > 200) & (f.min(1) < 252)]
        lum = np.bincount(f.min(1), minlength=256)
        lum = np.convolve(lum, np.ones(5), "same").argmax()
        s = np.median(f[np.abs(f.min(1).astype(int) - lum) < 3], 0) - 1
        for c in range(3):
            a[:, :, c] = np.clip(np.arange(256) * (PAPER[c] / s[c]), 0, PAPER[c]).round().astype(np.uint8)[a[:, :, c]]
        return Image.fromarray(a)
    s = np.array(sheet, float) if sheet else sheet_of(a)
    if s is None or s.min() < 240 or np.abs(s - PAPER).max() <= 1:
        return im
    x = np.arange(256, dtype=float)
    for c in range(3):
        over = x if s[c] >= 255 else PAPER[c] + (x - s[c]) * ((255 - PAPER[c]) / (255 - s[c]))
        a[:, :, c] = np.where(x <= s[c], x * (PAPER[c] / s[c]), over).clip(0, 255).round().astype(np.uint8)[a[:, :, c]]
    return Image.fromarray(a)


# ----------------------------------------------------------- making it small

def at(im, w):
    """At this width, with the edges a little firmer: the browser still has to
    fit the file to the screen, and that costs a line some of its black. Never
    lighter than what is next to it, or a white thread shows along every line."""
    if w >= im.width:
        return im
    sharp = im.width / w > 1.15
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS, reducing_gap=4)
    if not sharp:
        return im
    a = np.asarray(im)
    c, see = a[:, :, :3], a[:, :, 3:]
    k = np.ones((3, 3), np.uint8)
    s = cv2.addWeighted(c, 1.6, cv2.GaussianBlur(c, (0, 0), .6), -.6, 0)
    s = np.clip(s, cv2.erode(c, k), cv2.dilate(c, k))
    return Image.fromarray(np.dstack([s, see]) if see.shape[2] else s)


def lift(im):
    """Keep the sheet exactly on the page colour.

    The converter inside the encoder floors the two colour channels instead
    of rounding them, which turns #EFEEEC into #EEEFEA: a sheet faintly
    greener than the page it lies on, with an edge you can find. Half a
    level, spread over each two-by-two, puts the rounding back."""
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    k = (y % 2) * 2 + x % 2
    a = a + np.stack([k != 3, -(k % 2 == 0).astype(np.int16), np.ones_like(k)], -1).astype(np.int16)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if "A" in im.getbands():
        out.putalpha(im.getchannel("A"))
    return out


def light(im, path, quality, speed):
    lift(im).save(path, "AVIF", quality=quality, speed=speed, subsampling="4:2:0",
                  max_threads=1, advanced={"tune": "iq"})


def steps(stem, im, photo):
    """[(width, quality, speed)], the last one for a close up if it is wider
    than anything a page asks for. A photograph bears more than a drawing: its
    grain is what weighs, and nobody looks for it."""
    kind = family(stem)
    out = []
    for w in STEPS[kind]:
        # what is stretched to fill the screen cannot afford to lose anything
        large = w > 1300 and im.width > 2200
        fine = (76 if kind == "w-" else 70 if photo else 80) if large else 84
        if w >= im.width * .9:                 # the file itself is about this wide
            out.append((im.width, fine, 4))
            break
        out.append((w, fine, 6 if large else 4))
    shape = im.width / im.height
    if kind == "plate" and shape >= 1.3:
        near = max(4200, round(1668 * shape))
        near = min(near, im.width, 8192, round((16e6 * shape) ** .5))
        if near > 2600 * 1.3:
            out.append((near, 60 if photo else 68, 6))
    return out


def make(job):
    stem, what, folder, again = job
    im = opened(os.path.join(folder, what["file"]))
    if what.get("flat"):                       # cut out, but always seen on the page
        sheet = Image.new("RGB", im.size, PAPER)
        sheet.paste(im, mask=im.getchannel("A"))
        im = sheet
    if "box" in what:
        im = part(im, what["box"])
    im = on_paper(im, what.get("sheet"))
    said = []
    sizes = steps(stem, im, what["kind"] == "photo")
    kept = {f"{stem}-{w}.avif" for w, _, _ in sizes}
    for f in os.listdir(OUT):                  # widths it no longer comes in
        if f.rsplit("-", 1)[0] == stem and f.endswith(".avif") and f not in kept:
            os.remove(os.path.join(OUT, f))
    for w, q, sp in sizes:
        path = os.path.join(OUT, f"{stem}-{w}.avif")
        if again or not os.path.exists(path):
            light(at(im, w), path, min(q, what.get("fine", 100)), sp)
        said.append(f"{w}:{os.path.getsize(path) // 1024}")
    big, small = OLD[family(stem)]
    see = "A" in im.getbands()
    for wide, end in ((big, ""), (small, "-sm")):
        w = min(im.width, round(wide * min(1, im.width / im.height)))
        path = os.path.join(IMG, f"{stem}{end}.{'webp' if see else 'jpg'}")
        if see:
            at(im, w).save(path, "WEBP", quality=86, method=6)
        else:
            at(im, w).save(path, "JPEG", quality=86, optimize=True, progressive=True)
    return stem, im.size, said


if __name__ == "__main__":
    folder, *asked = sys.argv[1:]
    again = "--all" in asked
    only = [a for a in asked if not a.startswith("--")]
    table = json.load(open(os.path.join(HERE, "originals.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(IMG):
        if f.endswith("-poster.jpg"):
            Image.open(os.path.join(IMG, f)).save(
                os.path.join(OUT, f[:-4] + ".webp"), "WEBP", quality=86, method=6, use_sharp_yuv=True)
    jobs = [(s, w, folder, again) for s, w in table.items() if not only or s in only]
    with Pool(int(os.environ.get("HANDS", os.cpu_count()))) as p:
        for n, (stem, size, said) in enumerate(p.imap_unordered(make, jobs), 1):
            print(f"{n:3}/{len(jobs)} {stem:26} {size[0]}x{size[1]:<6} " + "  ".join(said) + " KB", flush=True)
