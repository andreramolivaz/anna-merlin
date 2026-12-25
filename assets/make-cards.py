# -*- coding: utf-8 -*-
"""
The picture a link shows when it is sent on WhatsApp, LinkedIn or by mail:
1200 x 630, one for the site and one for each page, cut from the plates.

    python3 assets/make-cards.py

Each line is a plate and the point of it to keep in the middle. JPEG, because
some of the apps that read these still know nothing newer.
"""
from PIL import Image
import os

IMG = "assets/img"
OUT = os.path.join(IMG, "og")
CARDS = {
    "home":            ("distributary-01", .50, .52),
    "distributary":    ("distributary-01", .50, .52),
    "house-in-common": ("house-in-common-01", .50, .52),
    "tilt":            ("tilt-01", .50, .60),
    "topo-on-topo":    ("topo-on-topo-model", .50, .50),
    "nha":             ("nha-05", .50, .50),
    "harvest-hub":     ("harvest-hub-07", .50, .50),
    "bloom-on-spring": ("bloom-render-garden", .50, .50),
    "explorations":    ("bamboo-u-06", .50, .44),
    "bamboo-u":        ("bamboo-u-06", .50, .44),
    "bench":           ("bench-01", .50, .54),
    "plaster-moss":    ("plaster-moss-01", .50, .50),
}

os.makedirs(OUT, exist_ok=True)
for name, (stem, cx, cy) in CARDS.items():
    im = Image.open(os.path.join(IMG, stem + ".jpg")).convert("RGB")
    k = min(im.width / 1200, im.height / 630)
    w, h = 1200 * k, 630 * k
    x = min(max(cx * im.width - w / 2, 0), im.width - w)
    y = min(max(cy * im.height - h / 2, 0), im.height - h)
    out = os.path.join(OUT, name + ".jpg")
    im.crop((round(x), round(y), round(x + w), round(y + h))).resize(
        (1200, 630), Image.LANCZOS).save(out, quality=86, optimize=True, progressive=True)
    print(f"{name:16s} from {im.width}x{im.height}  {os.path.getsize(out) // 1024} KB")
