# -*- coding: utf-8 -*-
"""
Write the pages from the content file.

Seven project pages that have to agree with one another, an index in front
of them and two more tabs beside: written by hand they drift apart within a
week, so they are generated from one description and one template.

    python3 build-site.py <site root>
"""
import os
import sys
from PIL import Image
from content import PROJECTS, EXPLORATIONS, WELCOME

ROOT = sys.argv[1]
IMG = os.path.join(ROOT, "assets", "img")

TABS = [("index.html", "home"), ("works.html", "works"),
        ("explorations.html", "explorations"), ("cv.html", "cv")]


def size(stem):
    for ext in ("jpg", "webp", "png"):
        p = os.path.join(IMG, f"{stem}.{ext}")
        if os.path.exists(p):
            with Image.open(p) as im:
                return im.width, im.height, ext
    raise SystemExit(f"missing picture: {stem}")


def picture(stem, alt, cls=""):
    w, h, ext = size(stem)
    sm = os.path.join(IMG, f"{stem}-sm.{ext}")
    srcset = ""
    if os.path.exists(sm):
        with Image.open(sm) as im:
            srcset = (f'\n       srcset="assets/img/{stem}-sm.{ext} {im.width}w, '
                      f'assets/img/{stem}.{ext} {w}w"')
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="assets/img/{stem}.{ext}"{srcset}\n'
            f'       width="{w}" height="{h}" loading="lazy" decoding="async"\n'
            f'       alt="{alt}">')


def film(stem, cap):
    """A short silent loop in place of a plate.

    Muted, looping and inline, because it is a drawing that moves rather
    than a film someone chose to watch — a play button would ask a
    question the page does not need to ask. The poster is the first frame,
    so the page shows the right thing before a byte of video has arrived,
    and anyone who has asked for less motion is given the controls and is
    left alone (`assets/js/film.js`)."""
    w, h, _ = size(f"{stem}-poster")
    return (f'<video class="film" autoplay muted loop playsinline\n'
            f'       poster="assets/img/{stem}-poster.jpg"\n'
            f'       width="{w}" height="{h}" aria-label="{cap}">\n'
            f'        <source src="assets/video/{stem}.mp4" type="video/mp4">\n'
            f'      </video>')


def caption(text, note):
    out = ""
    if text:
        out += f'\n      <figcaption>{text}'
        if note:
            out += f'<span class="plate-note">{note}</span>'
        out += '</figcaption>'
    elif note:
        out += f'\n      <figcaption><span class="plate-note">{note}</span></figcaption>'
    return out


def head(title, desc, css, current):
    nav = "\n".join(
        f'      <a class="nav-item" href="{href}" data-label="{label}"'
        f'{" aria-current=\"page\"" if href == current else ""}>\n'
        f'        <span>{label}</span>\n      </a>'
        for href, label in TABS)
    sheets = "\n".join(f'  <link rel="stylesheet" href="assets/css/{c}">' for c in css)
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
    for p in PROJECTS:
        cards.append(f"""      <li>
        <a class="work-card" href="work-{p['slug']}.html">
          <span class="work-shot">{picture(p['cover'], p['title'])}</span>
          <p class="work-name">{p['title']}</p>
          <p class="work-meta">{p['studio_line']}</p>
        </a>
      </li>""")
    return (head("works — Anna Merlin", "Works by Anna Merlin.",
                 ["site.css", "works.css"], "works.html") +
            '\n  <main class="works-page">\n    <ul class="works-grid">\n' +
            "\n".join(cards) +
            "\n    </ul>\n  </main>\n\n</body>\n</html>\n")


# -------------------------------------------------------- a single project

def project_page(p):
    out = [head(f"{p['title']} — Anna Merlin", f"{p['title']}, {p['studio_line']}.",
                ["site.css", "works.css"], "works.html")]
    out.append(f"""
  <main class="works-page">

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

    <p class="project-note">{p['text']}</p>

    <ul class="project-plates">""")

    for block in p["blocks"]:
        if block[0] == "one":
            _, stem, cap, note = block
            out.append(f"""      <li><figure>{picture(stem, cap or p['title'])}{caption(cap, note)}
      </figure></li>""")
        elif block[0] == "duo":
            _, stems, cap, note = block
            imgs = "\n        ".join(picture(s, cap or p["title"]) for s in stems)
            out.append(f"""      <li><figure class="duo">
        {imgs}{caption(cap, note)}
      </figure></li>""")
        elif block[0] == "row":
            figs = "\n        ".join(
                f'<figure>{picture(s, c)}{caption(c, None)}</figure>'
                for s, c in block[1])
            out.append(f"""      <li class="row">
        {figs}
      </li>""")
        elif block[0] == "film":
            _, stem, cap, note = block
            out.append(f"""      <li><figure>{film(stem, cap or p['title'])}{caption(cap, note)}
      </figure></li>""")
        elif block[0] == "para":
            out.append(f'      <li class="said"><p>{block[1]}</p></li>')

    out.append("    </ul>\n\n  </main>\n")
    if any(b[0] == "film" for b in p["blocks"]):
        out.append('  <script src="assets/js/film.js" defer></script>')
    out.append("\n</body>\n</html>\n")
    return "\n".join(out)


# ------------------------------------------------------------ explorations

def explorations_page():
    items = "\n".join(
        f'      <li><span class="exp-name">{n}</span></li>' for n in EXPLORATIONS)
    return (head("explorations — Anna Merlin",
                 "Explorations by Anna Merlin.",
                 ["site.css", "works.css"], "explorations.html") +
            f"""
  <main class="works-page">
    <h1 class="exp-title">explorations</h1>
    <ul class="exp-list">
{items}
    </ul>
    <p class="exp-note">Being photographed and drawn up. Back shortly.</p>
  </main>

</body>
</html>
""")


# -------------------------------------------------------------- the plates

def plates_js():
    lines = []
    for stem, title in WELCOME:
        w, h, ext = size(stem)
        kind = "photo" if "model" in stem else "draw"
        lines.append(f'  {{ src: "assets/img/{stem}.{ext}", w: {w:4d}, h: {h:4d}, '
                     f'kind: "{kind}", title: "{title}" }},')
    return ("""/* The plates on the field — the pictures from Anna's "welcome page pics".

   Most carry real transparency, so they lie over one another the way
   tracing paper does rather than each bringing its own white rectangle.
   The few that are whole rectangles stay as they are.

   Adding one: drop the file in assets/img, run assets/make-small.py, and
   add a line here with its true pixel size — a plate is never shown wider
   than w / TUNE.grain. */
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
