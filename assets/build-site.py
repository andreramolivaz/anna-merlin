# -*- coding: utf-8 -*-
"""
Write the pages from the content file.

Seven project pages that have to agree with one another, an index in front
of them and two more tabs beside: written by hand they drift apart within a
week, so they are generated from one description and one template.

    python3 build-site.py <site root>
"""
import base64
import io
import os
import re
import sys
from PIL import Image, ImageFilter
from content import PROJECTS, EXPLORATIONS, WELCOME

ROOT = sys.argv[1]
IMG = os.path.join(ROOT, "assets", "img")
SITE = "https://andreramolivaz.github.io/anna-merlin/"   # change it with the domain

TABS = [("index.html", "home"), ("works.html", "works"),
        ("explorations.html", "explorations"), ("cv.html", "cv")]


def size(stem):
    for ext in ("jpg", "webp", "png"):
        p = os.path.join(IMG, f"{stem}.{ext}")
        if os.path.exists(p):
            with Image.open(p) as im:
                return im.width, im.height, ext
    raise SystemExit(f"missing picture: {stem}")


# How wide each kind of picture is drawn. Without this the browser has to
# assume "as wide as the screen", and a phone fetched the large file for a
# square of 113 pixels.
COVER = "(max-width: 600px) 29.5vw, (max-width: 1360px) 30.6vw, 416px"
PLATE = "(max-width: 615px) calc(100vw - 32px), (max-width: 1360px) 95vw, 1288px"


def level(stems):
    """Two side by side take the width their shape asks for, so that they end
    up exactly as tall as each other. Returns the columns, and for each picture
    the width it is drawn at."""
    shape = [size(s)[0] / size(s)[1] for s in stems]
    part = [n / sum(shape) for n in shape]
    cols = " ".join(f"{100 * n:.4g}fr" for n in part)
    return cols, [f"(max-width: 560px) calc(100vw - 32px), (max-width: 1360px) "
                  f"{94 * n:.3g}vw, {1268 * n:.0f}px" for n in part]


def widths(stem):
    """The light copies there are of a picture, from make-pictures.py: those a
    page may ask for, and the one that is only for a close up, if there is."""
    folder = os.path.join(IMG, "r")
    hits = (re.fullmatch(re.escape(stem) + r"-(\d+)\.avif", f)
            for f in os.listdir(folder))
    all_ = sorted(int(m[1]) for m in hits if m)
    page = [w for w in all_ if w < 2900]
    return page, (all_[-1] if len(all_) > len(page) else None)


def preview(stem):
    """The picture at 32 pixels, out of focus, written into the page itself.

    It arrives with the text, so the place of a plate is never an empty
    rectangle: there is a soft version of the drawing in it from the first
    moment, and the real one lands on top. A cut-out gets none, because the
    preview would show through where the drawing is transparent."""
    w, h, ext = size(stem)
    with Image.open(os.path.join(IMG, f"{stem}.{ext}")) as im:
        if "A" in im.getbands():
            return ""
        small = im.convert("RGB").resize((32, max(1, round(32 * h / w))),
                                         Image.LANCZOS)
    b = io.BytesIO()
    small.filter(ImageFilter.GaussianBlur(1)).save(
        b, "WEBP", quality=90, method=6, use_sharp_yuv=True)
    data = base64.b64encode(b.getvalue()).decode()
    return f' style="background-image:url(data:image/webp;base64,{data})"'


def picture(stem, alt, sizes, now=False, first=False):
    """One picture: the light copies first, her original as the fallback.

    `now` is for what is on screen when the page opens; everything else
    waits its turn (`assets/js/ahead.js` sees to it that the turn comes
    before the thumb does)."""
    w, h, ext = size(stem)
    light, near = widths(stem)
    if not light:
        raise SystemExit(f"no light copies of {stem}: run assets/make-pictures.py")
    avif = ", ".join(f"assets/img/r/{stem}-{n}.avif {n}w" for n in light)
    sm = os.path.join(IMG, f"{stem}-sm.{ext}")
    old = ""
    if os.path.exists(sm):
        with Image.open(sm) as im:
            old = (f'\n         srcset="assets/img/{stem}-sm.{ext} {im.width}w, '
                   f'assets/img/{stem}.{ext} {w}w" sizes="{sizes}"')
    up = f' data-near="assets/img/r/{stem}-{near}.avif"' if near else ""
    how = 'loading="lazy" decoding="async"'
    if now:
        how = 'fetchpriority="high"' if first else 'loading="eager"'
    return (f'<picture><source type="image/avif" srcset="{avif}"\n'
            f'         sizes="{sizes}"><img src="assets/img/{stem}.{ext}"{old}\n'
            f'         width="{w}" height="{h}" {how}{up}{preview(stem)}\n'
            f'         alt="{alt}"></picture>')


def poster(stem):
    return f"assets/img/r/{stem}-poster.webp"


def film(stem, cap):
    """A short silent loop in place of a plate.

    Muted, looping and inline, because it is a drawing that moves rather
    than a film someone chose to watch — a play button would ask a
    question the page does not need to ask. The poster is the first frame,
    so the page shows the right thing before a byte of video has arrived,
    and anyone who has asked for less motion is given the controls and is
    left alone (`assets/js/film.js`).

    Nothing of it is fetched until it is nearly in view: two megabytes of
    film used to race the pictures for the same line."""
    w, h, _ = size(f"{stem}-poster")
    near = ""                           # the drawing it was made from, for a close up
    if os.path.exists(os.path.join(IMG, f"{stem}.jpg")):
        page, up = widths(stem)
        near = (f'\n       data-near="assets/img/r/{stem}-{up or page[-1]}.avif"'
                f' data-near-old="assets/img/{stem}.jpg"')
    return (f'<video class="film" muted loop playsinline preload="none"{near}\n'
            f'       poster="{poster(stem)}"\n'
            f'       width="{w}" height="{h}" aria-label="{cap}">\n'
            f'        <source src="assets/video/{stem}-sm.mp4" type="video/mp4" media="(max-width: 760px)">\n'
            f'        <source src="assets/video/{stem}.mp4" type="video/mp4">\n'
            f'      </video>')


def caption(text, note):
    out = ""
    if text:
        out += f'\n      <figcaption>{text}'
        if note:                        # what does not fit on one line, in two columns
            long = " long" if len(note) > 170 else ""
            out += f'<span class="plate-note{long}">{note}</span>'
        out += '</figcaption>'
    elif note:
        out += f'\n      <figcaption><span class="plate-note">{note}</span></figcaption>'
    return out


def card(title, desc, page, shot):
    """What a link shows when it is sent to somebody.

    WhatsApp, LinkedIn and the rest read these lines and nothing else, and
    they want whole addresses. The pictures are made by make-cards.py."""
    return (f'  <meta property="og:type" content="website">\n'
            f'  <meta property="og:site_name" content="Anna Merlin">\n'
            f'  <meta property="og:title" content="{title}">\n'
            f'  <meta property="og:description" content="{desc}">\n'
            f'  <meta property="og:url" content="{SITE}{page}">\n'
            f'  <meta property="og:image" content="{SITE}assets/img/og/{shot}.jpg">\n'
            f'  <meta property="og:image:width" content="1200">\n'
            f'  <meta property="og:image:height" content="630">\n'
            f'  <meta name="twitter:card" content="summary_large_image">\n')


def scripts(*names):
    return "".join(f'  <script src="assets/js/{n}.js" defer></script>\n' for n in names)


def head(title, desc, css, current, sent, still=None):
    nav = "\n".join(
        f'      <a class="nav-item" href="{href}" data-label="{label}"'
        f'{" aria-current=\"page\"" if href == current else ""}>\n'
        f'        <span>{label}</span>\n      </a>'
        for href, label in TABS)
    sheets = "\n".join(f'  <link rel="stylesheet" href="assets/css/{c}">' for c in css)
    if still:      # a browser looks ahead for pictures, but not for a film's poster
        sheets = (f'  <link rel="preload" as="image" fetchpriority="high"\n'
                  f'        href="{still}">\n' + sheets)
    return f"""<!doctype html>
<html lang="en" class="works">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
  <meta name="theme-color" content="#EFEEEC">
  <meta name="color-scheme" content="light">
  <link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="assets/img/favicon-32.png" sizes="32x32">
  <link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
  <link rel="manifest" href="site.webmanifest">
  <title>{title}</title>
  <meta name="description" content="{desc}">
{sent}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <!-- non-blocking: the page paints in the fallback face and swaps when
       the web fonts land, rather than holding the first paint for them -->
  <link rel="stylesheet" media="print" onload="this.media='all'"
        href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@300;400;600&display=swap">
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@300;400;600&display=swap"></noscript>

{sheets}
</head>

<body>
  <header class="site-header">
    <nav class="nav" aria-label="Sections">
{nav}
    </nav>
  </header>
"""


# ---------------------------------------------------------------- the index

def works_page():
    cards = []
    for i, p in enumerate(PROJECTS):         # all seven are on the first screen
        cards.append(f"""      <li>
        <a class="work-card" href="work-{p['slug']}.html">
          <span class="work-shot">{picture(p['cover'], p['title'], COVER, now=True, first=i < 3)}</span>
          <p class="work-name">{p['title']}</p>
          <p class="work-meta">{p['studio_line']}</p>
        </a>
      </li>""")
    return (head("works — Anna Merlin", "Works by Anna Merlin.",
                 ["site.css", "works.css"], "works.html",
                 card("works — Anna Merlin", "Works by Anna Merlin.", "works.html", "home")) +
            '\n  <main class="works-page">\n    <ul class="works-grid">\n' +
            "\n".join(cards) +
            "\n    </ul>\n  </main>\n"
            "\n" + scripts("tabs", "opening", "ahead") + "</body>\n</html>\n")


# -------------------------------------------------------- a single project

def project_page(p):
    opens = p["blocks"][0]                   # a film stands first on one page
    still = poster(opens[1]) if opens[0] == "film" else None
    out = [head(f"{p['title']} — Anna Merlin", f"{p['title']}, {p['studio_line']}.",
                ["site.css", "works.css"], "works.html",
                card(f"{p['title']} — Anna Merlin", f"{p['studio_line']}, {p['year']}.",
                     f"work-{p['slug']}.html", p["slug"]), still)]
    out.append(f"""
  <main class="works-page{' opens-on-two' if opens[0] == 'row' else ''}">

    <a class="back" href="works.html">&larr; all works</a>

    <div class="project-head">
      <h1 class="project-title">{p['title']}</h1>
      <dl class="project-facts">
        <dt>year</dt><dd>{p['year']}</dd>
        <dt>place</dt><dd>{p['place']}</dd>
        <dt>studio</dt><dd>{p['studio_line']}</dd>
        <dt>professor</dt><dd>{p['professor']}</dd>
      </dl>
    </div>

    <ul class="project-plates opens">""")

    seen = 1 if still else 0                 # the first two come with the page

    def shown(stem, alt, sizes):
        nonlocal seen
        seen += 1
        return picture(stem, alt, sizes, now=seen <= 2, first=seen == 1)

    for n, block in enumerate(p["blocks"]):
        if n == 1:                           # the first picture, then the words
            out.append(f"""    </ul>

    <p class="project-note">{p['text']}</p>

    <ul class="project-plates">""")
        if block[0] == "one":
            _, stem, cap, note = block
            out.append(f"""      <li><figure>{shown(stem, cap or p['title'], PLATE)}{caption(cap, note)}
      </figure></li>""")
        elif block[0] == "duo":
            _, stems, cap, note = block
            cols, wide = level(stems)
            imgs = "\n        ".join(shown(s, cap or p["title"], w)
                                    for s, w in zip(stems, wide))
            out.append(f"""      <li><figure class="duo" style="--level: {cols}">
        {imgs}{caption(cap, note)}
      </figure></li>""")
        elif block[0] == "row":
            cols, wide = level([s for s, _ in block[1]])
            figs = "\n        ".join(
                f'<figure>{shown(s, c, w)}{caption(c, None)}</figure>'
                for (s, c), w in zip(block[1], wide))
            out.append(f"""      <li class="row" style="--level: {cols}">
        {figs}
      </li>""")
        elif block[0] == "film":
            _, stem, cap, note = block
            out.append(f"""      <li><figure>{film(stem, cap or p['title'])}{caption(cap, note)}
      </figure></li>""")
        elif block[0] == "para":
            out.append(f'      <li class="said"><p>{block[1]}</p></li>')

    films = ["film"] if any(b[0] == "film" for b in p["blocks"]) else []
    out.append("    </ul>\n\n  </main>\n")
    out.append(scripts("tabs", "opening", "closer", *films, "ahead"))
    out.append("</body>\n</html>\n")
    return "\n".join(out)


# ------------------------------------------------------------ explorations

def explorations_page():
    items = "\n".join(
        f'      <li><span class="exp-name">{n}</span></li>' for n in EXPLORATIONS)
    return (head("explorations — Anna Merlin",
                 "Explorations by Anna Merlin.",
                 ["site.css", "works.css"], "explorations.html",
                 card("explorations — Anna Merlin", "Explorations by Anna Merlin.",
                      "explorations.html", "home")) +
            f"""
  <main class="works-page">
    <h1 class="exp-title">explorations</h1>
    <ul class="exp-list">
{items}
    </ul>
    <p class="exp-note">Being photographed and drawn up. Back shortly.</p>
  </main>

{scripts("tabs")}</body>
</html>
""")


# -------------------------------------------------------------- the plates

def plates_js():
    lines = []
    for stem, title in WELCOME:
        w, h, ext = size(stem)
        kind = "photo" if "model" in stem else "draw"
        lines.append(f'  {{ src: "assets/img/{stem}.{ext}", w: {w:4d}, h: {h:4d}, '
                     f'kind: "{kind}", light: {widths(stem)[0]}, title: "{title}" }},')
    return ("""/* The plates on the field — the pictures from Anna's "welcome page pics".

   Most are cut out, so they lie over one another without each bringing its
   own white rectangle. The few that are whole sheets go underneath.

   Adding one: a line in assets/originals.json and one in WELCOME
   (assets/content.py), then make-pictures.py and build-site.py. `light` lists
   the widths there are of it in assets/img/r; a plate is never shown wider
   than the last of them / TUNE.grain. */
window.PLATES = [
""" + "\n".join(lines) + "\n];\n\nwindow.PLATES_SPARE = [];\n")


if __name__ == "__main__":
    open(os.path.join(ROOT, "works.html"), "w", encoding="utf-8").write(works_page())
    for p in PROJECTS:
        open(os.path.join(ROOT, f"work-{p['slug']}.html"), "w",
             encoding="utf-8").write(project_page(p))
    open(os.path.join(ROOT, "explorations.html"), "w",
         encoding="utf-8").write(explorations_page())
    open(os.path.join(ROOT, "assets", "js", "plates.js"), "w",
         encoding="utf-8").write(plates_js())
    print(f"{len(PROJECTS)} project pages, the index, explorations and the field")
