# -*- coding: utf-8 -*-
"""
The picture a link shows when it is sent on WhatsApp, LinkedIn or by mail:
1200 x 630. A project or an exploration shows itself, cut from its plates; the
home page, the two indexes and the cv show no project at all, but what the site
opens on: her signature on the brown.

    python3 assets/make-cards.py

Each line is a plate and the point of it to keep in the middle. JPEG, because
some of the apps that read these still know nothing newer.
"""
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from PIL import Image, ImageChops, ImageDraw
import os
import re

IMG = "assets/img"
OUT = os.path.join(IMG, "og")
CARDS = {
    "distributary":    ("distributary-01", .50, .52),
    "house-in-common": ("house-in-common-01", .50, .52),
    "tilt":            ("tilt-01", .50, .60),
    "topo-on-topo":    ("topo-on-topo-model", .50, .50),
    "nha":             ("nha-05", .50, .50),
    "harvest-hub":     ("harvest-hub-07", .50, .50),
    "bloom-on-spring": ("bloom-render-garden", .50, .50),
    "bamboo-u":        ("bamboo-u-06", .50, .44),
    "bench":           ("bench-01", .50, .54),
    "plaster-moss":    ("plaster-moss-01", .50, .50),
}

BROWN, WHITE = (136, 124, 110), (255, 255, 255)     # as in intro.css
ACROSS = 560        # some apps cut a square out of the middle: it stays whole


class Outline(BasePen):
    """The signature as polygons, fine enough that no corner shows."""
    def __init__(self, k):
        super().__init__(None)
        self.k, self.shapes = k, []

    def _moveTo(self, p): self.shapes.append([p])
    def _lineTo(self, p): self.shapes[-1].append(p)

    def _curveToOne(self, b, c, d):
        a = self.shapes[-1][-1]
        for i in range(1, 25):
            t, u = i / 24, 1 - i / 24
            self.shapes[-1].append(tuple(
                u**3 * a[n] + 3 * u * u * t * b[n] + 3 * u * t * t * c[n] + t**3 * d[n]
                for n in (0, 1)))


def signature():
    """The same vector that stands in cv.html, white on the brown."""
    with open("cv.html", encoding="utf-8") as f:
        svg = re.search(r'class="signature-mark" viewBox="0 0 (\d+) (\d+)".*?<path d="([^"]+)"',
                        f.read(), re.S)
    w, h, fine = int(svg[1]), int(svg[2]), 6
    k = ACROSS / w * fine
    pen = Outline(k)
    parse_path(svg[3], pen)
    mask = Image.new("1", (ACROSS * fine, round(h * k)))
    for shape in pen.shapes:                 # a loop inside a letter is a hole
        one = Image.new("1", mask.size)
        ImageDraw.Draw(one).polygon([(x * k, y * k) for x, y in shape], fill=1)
        mask = ImageChops.logical_xor(mask, one)
    mask = mask.convert("L").resize((ACROSS, round(h * k / fine)), Image.LANCZOS)
    sheet = Image.new("RGB", (1200, 630), BROWN)
    sheet.paste(WHITE, ((1200 - mask.width) // 2, (630 - mask.height) // 2), mask)
    # under its own name, and under the two that the apps which keep a copy of
    # an old preview may still ask for
    for name in ("signature", "home", "explorations"):
        sheet.save(os.path.join(OUT, name + ".jpg"), quality=92, subsampling=0, optimize=True)


os.makedirs(OUT, exist_ok=True)
signature()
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
