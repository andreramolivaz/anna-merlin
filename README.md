# anna merlin — site

A static site. No build step, nothing to install: upload the folder to any
host, or run it locally with

    python3 -m http.server

`index.html` is the way in. `.nojekyll` sits in the root because GitHub
Pages otherwise runs the repo through Jekyll.

## Pages

| file | what it does |
|---|---|
| `index.html` | the welcome page: the signature, then the field of plates |
| `works.html` | the index of projects — three squares to a row |
| `work-<slug>.html` | one project each, seven of them |
| `explorations.html` | bamboo u, bench, plaster & moss — named, awaiting pictures |
| `cv.html` | the cv on one sheet: on a laptop all of it stands in the window |

The seven project pages and the index are **generated**, not hand-written,
because seven pages that have to agree with one another drift apart within a
week. Everything they say lives in `assets/content.py`; `assets/build-site.py`
writes the html from it and regenerates `assets/js/plates.js` at the same
time. Edit the content file, then run

    cd <site root> && PYTHONPATH=assets python3 assets/build-site.py .

A project is described as a list of blocks, in the order her own document
puts them:

    ("one",  stem, caption, note)          one picture, full width
    ("duo",  [stem, stem], caption, note)  two side by side, one caption
    ("row",  [(stem, caption), ...])       two side by side, a caption each
    ("film", stem, caption, note)          a short silent loop, full width
    ("para", text)                         a paragraph of hers between plates

The first block of a project stands above its text, whatever it is, so that a
page opens on a picture.

`cv.html` and `index.html` are hand-written and are not touched by the
generator.

## What a link shows

WhatsApp, LinkedIn and mail read a few `og:` lines in the head of a page and
show the picture they name. The generator writes them (`card()` in
`build-site.py`); `index.html` and `cv.html` carry theirs by hand. The pictures
are in `assets/img/og/`, cut by `assets/make-cards.py`: one for the site, one
for each project. They need whole addresses, so when the site gets its own
domain change `SITE` in `build-site.py` and the same lines in those two pages.

## The mark

There is no wordmark in the header any more. Her signature belongs to the
intro alone, so that what she actually wrote stays distinct from what is set
in type; the browser tab carries a brown square with `am` in the site's own
face instead. `assets/make-mark.py` writes the svg and the three pngs, with
the letters converted to outlines — a favicon is rendered outside the page
and cannot count on a web font.

## The signature, and one thing not to try again

The mark is a filled vector path — the true outline of her signature —
revealed through an svg mask by a stroke that traces the real centreline.

I once replaced all that with the centreline stroked directly. It is far
cheaper: no mask buffer to rebuild each frame, and it took the page from
39 KB to 11 KB. It is also wrong, and the way it is wrong is worth writing
down. Her hand tapers — thin through the joins and the l and the i, full in
the loops — and a stroke of one width thickens exactly the parts that should
be light. I had calibrated the width by dividing the mark's area by the
length of its centreline, which gives 5.96 and looks right on a laptop at
310px. At 226px on a phone it read as heavy and blunt. The measurement was
not wrong; it was answering the wrong question, because an average cannot
carry a taper. The faithful version is back.

One trap: the gap in the dash pattern is twice the dash, and that is not
arbitrary. With an equal gap the far end of each path lands exactly where the
next dash begins — a dash of zero length, which a round linecap still draws
as a dot. It once left two white specks hanging in mid-air ahead of the pen.
If you touch `stroke-dasharray`, keep the gap long.

## Why the intro stays smooth over a real connection

Locally everything is already on the disk, so nothing competes with the
signature. Over a real connection the same page has work arriving while the
pen is moving, and the writing is a main-thread animation — every frame
redraws a mask. Safari feels that far more than Chrome does.

So nothing at all is fetched while it writes. The plates keep their sources
in `data-src` until `intro:written` fires, and the web fonts are injected on
the same event. Measured from a cold load: zero image requests and zero font
requests before the pen goes down. The hold, the erasing and the fade cover
the wait. Tapping to skip fires the same event, so the field is never left
waiting for a cue three seconds away.

Three other things used to compete with it, and all three are gone: the field
ran its loop behind the intro (it now parks itself while `html.intro-up` is
set), twelve plates carried `mix-blend-mode: multiply` (the page colour is
baked into the files instead), and the fade animated a `filter: blur()`
(opacity and transform do the same job on the compositor).

## The strips behind an iPhone's bars

Safari leaves a strip above the page and one below it, behind its own bars,
and colours them itself. A layer that is `fixed` at that edge lends the strip
its colour, and the strip keeps it until the layer is gone. With nothing fixed
there it shows the page's own background, frame by frame.

So on the home page nothing that reaches an edge is `fixed`, and the ground
goes from brown to paper as the background of `html`, together with the
signature's own (top of `gallery.css`). The two share one duration and one
curve: change one and change the other.

## Pictures

`assets/build-images.py` turns the originals into what the site serves. It
takes a `plan.json` of `{kind: {stem: source}}` and writes a full and a small
copy of each, where kind is `cover`, `project` or `welcome`.

Two rules it follows:

- Anything carrying a real alpha channel is written as **WebP**. A cut-out
  saved as PNG keeps every pixel of the background it no longer needs and
  comes out several times larger for nothing.
- A **white sheet is mapped onto the page colour**, and only a white one.
  The sheets these were shot and scanned on run from about 244 to 255 and are
  not neutral, so a flat multiply leaves each a few levels off the page —
  exactly the faint box it was meant to remove. Each file is measured instead:
  its own sheet is sent to `--paper` and the tone on either side is stretched
  to follow. The sheet is read as the commonest pale tone in the whole
  picture, not from the border, because several drawings carry contour lines
  in the border and a border reading washes them out. A render with a beige
  sky reads as "pale" too, so the mapping only runs when every channel of the
  sheet is 240 or above.

`assets/make-small.py` writes the `-sm` copies on their own, for when a
picture is added by hand. Run it from the site root.

`assets/make-responsive.py` writes `assets/img/r/`: every picture at the few
widths it is really drawn at, as AVIF, which needs about half the bytes for
the same drawing. The files beside them are the originals and the fallback
for a browser too old for AVIF. So a new picture goes: into `assets/img`,
then `make-small.py`, `make-responsive.py`, `build-site.py`.

`assets/parse_docx.py` is how the captions got here: Google Docs refuses to
export a large document, but a DOCX export carries every embedded picture
downsampled to 2048px **in document order**, which is what matches each
caption to the picture it belongs to.

## Why the pictures are there before the thumb is

They were not, at first. The markup offered two sizes of each picture and
never said how wide the picture is *drawn*, and a browser that is not told
assumes the whole width of the screen. A phone was fetching the 1000px cover
for a square of 113, seven times over. That line is `sizes`: it lives at the
top of `picture()` in `build-site.py` as `COVER`, `PLATE` and `PAIR`, and if
the grid or the page width ever changes, those three change with it.

The rest is order:

- What is on screen when a page opens is asked for at once. Everything else
  is lazy, and `assets/js/ahead.js` asks for it as soon as the first
  pictures have landed, two at a time, instead of waiting for the scroll.
- On the index the same script then fetches each project's page and its
  first picture, so a project opens with its picture already here. The home
  page does it for the index, once the field is up — never while the
  signature writes.
- Every picture carries itself at 32 pixels, out of focus, inside the html.
  Its place is never blank, even on a bad line.
- A film is fetched only when it is nearly in view, and after its own still.
  Phones get the `-sm` one, made with

      ffmpeg -i assets/video/X.mp4 -vf scale=1088:680:flags=lanczos \
        -c:v libx264 -preset veryslow -crf 25 -pix_fmt yuv420p -an \
        -movflags +faststart assets/video/X-sm.mp4

Measured in Safari's engine at phone size, on a slow 2.5 Mbit/s line: the
index went from 4.6 seconds to 0.7 for all seven covers, and the average wait
for a picture, over all the pages, from 1.4 seconds to 0.02.

## Colour

All of it sits at the top of `assets/css/site.css` as variables.

    --paper       #EFEEEC   the page
    --ink         #171614   type
    --brown       #887C6E   the intro ground, the tab square, the numbers

The signature is white on that brown — that is `--intro-ink`, at the top of
`assets/css/intro.css`.

## Type

`--font-sans` leads with **Nirmala UI**, which is what the portfolio pdf is
set in. Windows machines have it; everywhere else **Source Sans 3** at weight
300 stands in, the closest match in metrics and colour.

Nirmala ships no semibold, so `--font-bold` routes the bold state to Source
Sans 3, which carries a real 600. A synthesised semibold looks smeared.

## The tabs

A tab thickens under the cursor and does nothing else — no second hand, no
change of colour. The bold weight is reserved in a hidden copy of the word
behind it, so the row is already as wide as its heaviest state and nothing
reflows when the weight changes.

Four tabs, and *explorations* is twelve letters, so below 430px the row gives
up tracking before it gives up a tab.

On a page that scrolls they step aside: off on the way down, back at the first
move up, on a strip of the page colour (`assets/js/tabs.js`). They used to lie
over whatever passed under them, and over a dark render nobody could read
either.

## From the index to a project

The square that is tapped grows into the first picture of the project, and
goes back into its place on the return. It is the browser's own page
transition: both pages say they take part (`@view-transition` in `works.css`),
and the two pictures carry the same name. `assets/js/opening.js` gives the name
to the right cover, because only one at a time may have it. A browser that
does not know the idea just opens the page, and so does one that has been
asked for less motion. The home page takes no part: its first frame belongs to
the signature.

Every project therefore opens on the picture of its cover. Where that one is a
square or a portrait (`nhà`, `harvest hub`) it would be taller than a laptop's
window on its own, so it stands beside another, first of the two; on a phone it
is still one picture, then the words, then the other.

Pictures side by side are always as tall as each other: each takes the width
its shape asks for (`level()` in `assets/build-site.py`).

## A drawing, close up

`assets/js/closer.js`. Any picture on a project page opens on a tap at a size
that can be read: it fills the height of the screen and is never less than
about twice what it was. The point under the finger stays under the finger, a
finger or the mouse moves it, and a tap, the cross or Escape puts it back.

A film made from one of her drawings (`house-in-common-07`) opens that drawing
in the same way: the still and the film carry the same name, and `film()` in
`assets/build-site.py` writes down where the drawing is.

## How the field moves

`assets/js/gallery.js`. The plates lie on one endless sheet: each one lives
inside a tile larger than the window, and every frame its position is folded
back into that tile, so the sheet seams up beyond the edge of the screen.

It is laid out in columns with the same gap everywhere, so no plate ever
covers another, and every plate takes the same area whatever its shape. They
are dealt like a chessboard, photographs and renders on one colour and line
drawings on the other: which one lands where is new at every visit, that the
page is balanced is not.

The sheet travels by itself, a little faster on a laptop than on a phone, in a
direction drawn at every visit, and keeps bending slightly one way and the
other. A hand can take hold of it whenever it likes; when it lets go the sheet
runs on, and keeps the way it was sent.

The numbers to turn are in `TUNE`, at the top:

    size      a plate's side: so many px plus a share of the window
    range     the least and the most that can be
    phone     on a phone, a share of the screen's width instead
    air       the space around a plate, against its side
    speed     px a second when nobody is touching, plus a share of the window
    turn      how fast it may wander off its line
    glide     seconds a push takes to die down
    grain     source pixels per css pixel, at least

Want it busier? Lower `air`. Want more empty space? Raise it.

`w` and `h` in `plates.js` are the real pixel dimensions of the file, and
they are not decoration: a plate is never shown wider than `w / TUNE.grain`,
so a small original sits smaller rather than being blown up soft.

A plate may name a `project` and a `year`; it does not have to. The welcome
plates carry a title only, and the caption and the full view both work either
way.

## The full view

Laid out as a flex column that is told to fit, rather than a picture given a
height worked out by hand. The image is allowed to shrink — `min-height: 0`
is what permits that inside a flex column — and the caption keeps its own
row, so it cannot be pushed off the bottom of a phone.

The natural width of a plate reaches the image as a custom property, not as
an inline `max-width`. An inline `max-width` beats the stylesheet, and a
1200px plate then runs off the side of a 390px phone — which is exactly what
it was doing.

## What responds to what

Drag it, and it stays under the hand point for point. Two fingers on a
trackpad, a wheel, the arrow keys. Click or tap a plate to open it full size;
Escape, the cross, or a click outside closes it. A pointer that is only passing
over does nothing at all: nothing moves towards it, nothing fades.

Tabbing moves between plates, and the focused one is carried to the middle of
the field and waits there.

Anyone who has asked their system to reduce motion doesn't get the automatic
drift: the field only moves when they move it.
