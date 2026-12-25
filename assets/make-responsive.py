# -*- coding: utf-8 -*-
"""
Write the light copies the pages actually serve.

Two things used to make a phone wait. The markup offered two sizes of each
picture but never said how wide the picture is *drawn*, so the browser took
it to be as wide as the screen and fetched the large file for a square of
113 pixels. And the files were JPEG, which needs about twice the bytes AVIF
does for the same drawing.

So every picture gets a few widths, chosen from the places it appears, as
AVIF. The JPEG and WebP files beside them stay where they are: they are the
originals these are made from, and the fallback for a browser too old for
AVIF.

    python3 assets/make-responsive.py            only what is missing
    python3 assets/make-responsive.py --all      everything again

The widths, and why these:

  cover    a third of the page: 113 css px on a phone at 3x is 339, 130 on
           the largest iPhone is 390; 416 on a desktop at 2x is 832
  plate    the full column: 358 css px at 3x is 1074, 408 on the largest
           iPhone is 1224; one of a pair on a desktop at 2x is 1264
  w-       the field on the home page, the two sizes it already used
  -poster  the still a film starts from, which can only be one file: WebP
"""
from PIL import Image
from multiprocessing import Pool
import glob
import numpy as np
import os
import sys

IMG = "assets/img"
OUT = os.path.join(IMG, "r")
WIDTHS = {"cover": (400, 640), "w-": (560,), "plate": (780, 1280)}
SMALL, FULL = 61, 66     # the small ones are only ever seen at 2x and 3x


def kind(stem):
    return "cover" if stem.startswith("cover") else "w-" if stem.startswith("w-") else "plate"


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


def job(a):
    path, w, full, out = a
    im = Image.open(path)
    im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    if out.endswith(".webp"):
        im.save(out, "WEBP", quality=82, method=6, use_sharp_yuv=True)
        return os.path.getsize(out)
    if w < im.width:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    lift(im).save(out, "AVIF", quality=FULL if w == full else SMALL, speed=4,
                  subsampling="4:2:0", advanced={"tune": "iq"})
    return os.path.getsize(out)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for path in sorted(glob.glob(f"{IMG}/*.jpg") + glob.glob(f"{IMG}/*.webp")):
        stem = os.path.splitext(os.path.basename(path))[0]
        if stem.endswith("-sm") or stem.startswith("anna"):
            continue
        full = Image.open(path).width
        if stem.endswith("-poster"):
            out = f"{OUT}/{stem}.webp"
            if "--all" in sys.argv or not os.path.exists(out):
                jobs.append((path, full, full, out))
            continue
        for w in [w for w in WIDTHS[kind(stem)] if w < full * .9] + [full]:
            out = f"{OUT}/{stem}-{w}.avif"
            if "--all" in sys.argv or not os.path.exists(out):
                jobs.append((path, w, full, out))
    with Pool(os.cpu_count()) as p:
        size = sum(p.imap_unordered(job, jobs))
    print(f"{len(jobs)} files, {size / 1048576:.1f} MB")
