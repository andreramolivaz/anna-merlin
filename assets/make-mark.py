"""
The mark: a brown square with her initials cut into it.

She asked for a dark-beige square in the browser tab. A plain square says
nothing at all, and a square carrying a drawn signature would be unreadable
at sixteen pixels — and would also break the rule the site already keeps,
that handwriting belongs to the signature alone and everything else is set
in type. So the square carries "am" in the site's own face, lowercase, the
way her project titles are set.

The letters are written as outlines rather than as SVG text, because a
favicon is rendered outside the page and cannot count on a web font.

    python3 make-mark.py <out dir>
"""
import os
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image, ImageDraw, ImageFont

SRC = "/usr/share/fonts/truetype/google-fonts/ofl/sourcesans3/SourceSans3[wght].ttf"
BROWN = "#887C6E"
PAPER = "#EFEEEC"
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
STATIC = os.path.join(OUT, "_sourcesans-300.ttf")


def light_face():
    font = instancer.instantiateVariableFont(TTFont(SRC), {"wght": 350})
    font.save(STATIC)
    return STATIC


def outline(path, text="am"):
    """The word as one SVG path, in font units, with its own bounding box."""
    font = TTFont(path)
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    d, x = [], 0
    for ch in text:
        name = cmap[ord(ch)]
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        piece = pen.getCommands()
        if piece:
            d.append(f'<path transform="translate({x} 0)" d="{piece}"/>')
        x += glyphs[name].width
    # measure from the glyph bounds, not the advance: the square is centred
    # on the ink, which is what the eye reads, not on the sidebearings
    from fontTools.pens.boundsPen import BoundsPen
    xmin = ymin = 1e9
    xmax = ymax = -1e9
    adv = 0
    for ch in text:
        name = cmap[ord(ch)]
        bp = BoundsPen(glyphs)
        glyphs[name].draw(bp)
        if bp.bounds:
            a, b, c, e = bp.bounds
            xmin, ymin = min(xmin, a + adv), min(ymin, b)
            xmax, ymax = max(xmax, c + adv), max(ymax, e)
        adv += glyphs[name].width
    return "".join(d), (xmin, ymin, xmax, ymax), font["head"].unitsPerEm


def svg(size=64, inset=0.52):
    """inset: how much of the square's width the ink takes."""
    d, (xmin, ymin, xmax, ymax), upm = outline(light_face())
    w, h = xmax - xmin, ymax - ymin
    scale = size * inset / w
    # centre the ink in the square, and flip: font y runs up, svg y runs down
    tx = size / 2 - (xmin + w / 2) * scale
    ty = size / 2 + (ymin + h / 2) * scale
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}">'
        f'<rect width="{size}" height="{size}" fill="{BROWN}"/>'
        f'<g fill="{PAPER}" transform="translate({tx:.3f} {ty:.3f}) '
        f'scale({scale:.5f} -{scale:.5f})">{d}</g></svg>'
    )


def png(path, size, inset=0.52):
    im = Image.new("RGBA", (size, size), BROWN)
    draw = ImageDraw.Draw(im)
    # find the point size whose ink is `inset` of the square
    pt = size
    for _ in range(40):
        f = ImageFont.truetype(STATIC, pt)
        box = draw.textbbox((0, 0), "am", font=f)
        wide = box[2] - box[0]
        if abs(wide - size * inset) < 0.5:
            break
        pt = max(1, pt * (size * inset) / max(wide, 1))
    f = ImageFont.truetype(STATIC, round(pt))
    box = draw.textbbox((0, 0), "am", font=f)
    draw.text(((size - (box[2] - box[0])) / 2 - box[0],
               (size - (box[3] - box[1])) / 2 - box[1]), "am", font=f, fill=PAPER)
    im.save(path)


if __name__ == "__main__":
    light_face()
    open(os.path.join(OUT, "favicon.svg"), "w").write(svg())
    png(os.path.join(OUT, "favicon-32.png"), 32)
    png(os.path.join(OUT, "apple-touch-icon.png"), 180, inset=0.46)
    png(os.path.join(OUT, "icon-512.png"), 512)
    os.remove(STATIC)
    print("mark written")
