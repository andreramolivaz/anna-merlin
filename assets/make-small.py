"""
Write a small copy of every picture, for phones.

A plate on the field is drawn about 240 css pixels wide on a phone, and a
square on the works index about 115 — a fifth of the area of the file a
desktop needs. Serving the large one to a phone was costing several seconds
on a mobile connection, and the signature had to wait for it.

Each picture therefore gets a -sm copy beside it, and the markup offers
both through srcset. The browser picks; a retina desktop still gets the
large one.

WebP keeps its alpha, so a drawing that was cut out stays cut out.

    python3 assets/make-small.py
"""
from PIL import Image
import glob
import os

WIDE = {"cover": 500, "w-": 560}      # by prefix
DEFAULT = 850


def wide_for(name):
    for prefix, w in WIDE.items():
        if name.startswith(prefix):
            return w
    return DEFAULT


def small_name(path):
    stem, ext = os.path.splitext(path)
    return f"{stem}-sm{ext}"


count = 0
for path in sorted(glob.glob("assets/img/*.jpg") + glob.glob("assets/img/*.webp")):
    name = os.path.basename(path)
    if "-sm." in name or name.startswith(("favicon", "icon-", "apple-")):
        continue
    im = Image.open(path)
    out = im.copy()
    wide = wide_for(name)
    if out.width > wide:
        out.thumbnail((wide, wide * 6), Image.LANCZOS)
    if path.endswith(".webp"):
        out.save(small_name(path), "WEBP", quality=82, method=6)
    else:
        out.convert("RGB").save(small_name(path), "JPEG",
                                quality=82, optimize=True, progressive=True)
    count += 1

big = sum(os.path.getsize(f) for f in glob.glob("assets/img/*")
          if "-sm." not in os.path.basename(f))
sml = sum(os.path.getsize(f) for f in glob.glob("assets/img/*-sm.*"))
print(f"{count} pictures   large {big/1048576:.2f} MB   small {sml/1048576:.2f} MB")
