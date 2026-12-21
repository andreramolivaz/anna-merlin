"""
Turn the Drive material into the files the site serves.

Three kinds of picture arrive, and each wants different treatment:

  covers     square, shown at about 360 css px in the grid
  project    full-width plates on a project page, up to about 820 css px
  welcome    cut-outs with real transparency, drifting on the field

Anything carrying an alpha channel is written as WebP, because a cut-out
saved as PNG keeps every pixel of a flat background it no longer needs and
comes out several times larger for no visible gain. Everything else is JPEG.

White sheets are mapped onto the page colour, but only when the sheet really
is white (every channel at 240 or above). A render with a beige sky reads as
"pale" too, and shifting that would drain the picture.
"""
from PIL import Image
import numpy as np
import os
import sys

PAPER = (239, 238, 236)      # --paper, #EFEEEC
PALE = 200                   # below this a pixel is work, not sheet
SHEET_IS_WHITE = 240         # only a sheet this bright gets mapped

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"

SIZES = {                    # long edge, full and small
    "cover":   (1000, 500),
    "project": (1700, 850),
    "welcome": (1100, 560),
}


def sheet_of(a):
    flat = a.reshape(-1, 3)
    pale = flat[flat.mean(1) > PALE]
    if len(pale) < len(flat) * 0.05:
        return None
    return np.array([np.bincount(pale[:, c], minlength=256)[PALE:].argmax() + PALE
                     for c in range(3)], float)


def curve(src, dst):
    x = np.arange(256, dtype=float)
    below = x * (dst / src)
    above = x if src >= 255 else dst + (x - src) * ((255 - dst) / (255 - src))
    return np.where(x <= src, below, above).clip(0, 255).round().astype(np.uint8)


def on_paper(im):
    """Sit a white sheet exactly on the page colour; leave anything else."""
    a = np.array(im.convert("RGB"))
    sheet = sheet_of(a)
    if sheet is None or sheet.min() < SHEET_IS_WHITE:
        return im, None
    if np.abs(sheet - PAPER).max() <= 1:
        return im, None
    for c in range(3):
        a[:, :, c] = curve(float(sheet[c]), PAPER[c])[a[:, :, c]]
    return Image.fromarray(a), tuple(sheet.astype(int))


def has_alpha(im):
    if "A" not in im.getbands():
        return False
    a = np.array(im.getchannel("A"))
    return bool((a < 250).mean() > 0.005)     # a token alpha channel is not alpha


def write(im, stem, kind):
    """Write the full and the small copy, and return the pair of names."""
    big, small = SIZES[kind]
    alpha = has_alpha(im)
    ext = "webp" if alpha else "jpg"
    im = im.convert("RGBA") if alpha else im.convert("RGB")
    if not alpha:
        im, moved = on_paper(im)
    else:
        moved = None

    for wide, suffix in ((big, ""), (small, "-sm")):
        copy = im.copy()
        if max(copy.size) > wide:
            copy.thumbnail((wide, wide), Image.LANCZOS)
        path = os.path.join(OUT, f"{stem}{suffix}.{ext}")
        if alpha:
            copy.save(path, "WEBP", quality=84, method=6)
        else:
            copy.save(path, "JPEG", quality=85, optimize=True, progressive=True)
    note = f"  sheet {moved} -> paper" if moved else ""
    print(f"  {stem:28s} {ext:4s} {im.size[0]}x{im.size[1]}{note}")
    return f"{stem}.{ext}"


if __name__ == "__main__":
    import json
    os.makedirs(OUT, exist_ok=True)
    plan = json.load(open("plan.json", encoding="utf-8"))
    written = {}
    for kind, items in plan.items():
        print(f"== {kind}")
        for stem, source in items.items():
            Image.MAX_IMAGE_PIXELS = None
            written[stem] = write(Image.open(source), stem, kind)
    json.dump(written, open("written.json", "w"), indent=1)
