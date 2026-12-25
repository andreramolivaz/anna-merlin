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
| `explorations.html` | the index of explorations, on the same grid |
| `exploration-<slug>.html` | one each: bamboo u, bench, plaster & moss |
| `cv.html` | who she is, and at the foot of the window how to reach her |

The project pages, the explorations and their two indexes are **generated**,
not hand-written, because ten pages that have to agree with one another drift
apart within a week. Everything they say lives in `assets/content.py`, as
`PROJECTS` and `EXPLORATIONS`; `assets/build-site.py` writes the html from it
and regenerates `assets/js/plates.js` at the same time. Edit the content file,
then run

    cd <site root> && PYTHONPATH=assets python3 assets/build-site.py .

A project and an exploration are described in the same way, as a list of
blocks, in the order her own document puts them:

    ("one",  stem, caption, note)          one picture, full width
    ("duo",  [stem, stem], caption, note)  two side by side, one caption
    ("row",  [(stem, caption), ...])       two or three side by side, a caption each
    ("film", stem, caption, note)          a short silent film, full width
    ("para", text)                         a paragraph of hers between plates

The first block stands above the text, whatever it is, so that a page opens on
a picture.

`cv.html` and `index.html` are hand-written and are not touched by the
generator.

## What a link shows

WhatsApp, LinkedIn and mail read a few `og:` lines in the head of a page and
show the picture they name. The generator writes them (`card()` in
`build-site.py`); `index.html` and `cv.html` carry theirs by hand. The pictures
are in `assets/img/og/`, made by `assets/make-cards.py`: each project and
each exploration shows itself; the home page, the two indexes and the cv show
no project, only the signature on the brown. The home page is sent without a
description (`index.html` says how). They need whole addresses: should the domain ever
change, change `SITE` in `build-site.py`, the same lines in those two pages,
`robots.txt` and `CNAME`.

## The address

`byannamerlin.com`, bought from Cloudflare on 25 December 2026; it renews
itself every year. Two records there, `@` and `www`, both `CNAME` to
`andreramolivaz.github.io`, both "DNS only": with Cloudflare's proxy on, GitHub
cannot renew the certificate. The `CNAME` file in the root is what tells GitHub
which domain this is, so it must not be deleted. The old address,
`andreramolivaz.github.io/anna-merlin`, sends people on to the new one.

For search engines there are `sitemap.xml` (written by `build-site.py`),
`robots.txt`, a `canonical` line and a description in every page, and in
`index.html` and `cv.html` a few lines of data that say who Anna is.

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

All of them come from Anna's own files, never from a picture pasted into a
Google document: Google cuts those down to 2048 pixels by keeping one point in
five and dropping the rest, and a line one pixel wide comes out as dashes.
Every drawing on the site was like that until December 2026.

`assets/originals.json` says which file of her Drive each picture is, and which
part of it is shown. The files themselves are not here: they are two hundred
megabytes. Put them in a folder, laid out as the paths in that list say, then

    python3 assets/make-pictures.py <folder>            what is missing
    python3 assets/make-pictures.py <folder> --all      everything again
    PYTHONPATH=assets python3 assets/build-site.py .

It writes, for each picture, a few widths as AVIF in `assets/img/r/`, and a
JPEG or a WebP beside them for a browser too old for AVIF. Why those widths and
that quality is said at the top of the file. A new picture is one line in
`originals.json` and one in `content.py`.

What it takes care of:

- A **white sheet is laid on the colour of the page**, and only a white one.
  The sheets run from about 244 to 255 and are not neutral, so a flat multiply
  leaves a faint box around each. Its own sheet is measured, as the commonest
  pale tone in the whole picture, and sent to `--paper`. A render with a pale
  sky is not a sheet: below 240 nothing is touched.
- Some of her sheets are CMYK. They are brought to sRGB through their own
  profile, or the greens come out grey.
- What is cut out keeps its transparency, and the empty margin around it is
  left off, so that it is as large as it looks. With `"flat"` it is laid on the
  colour of the page instead, which weighs less: for one that nothing lies under.
- A photograph from a phone is stood upright: the phone only writes down which
  way it was held.
- A sketch photographed or scanned has a sheet that is not one colour.
  `"sheet": "scan"` evens it out before it is laid on the page.
- A drawing made smaller is sharpened very slightly, because the browser fits
  it to the screen once more and that costs a line some of its black.

In `originals.json`, `google-docs/` marks the few whose own file could not be
had: some are over the ten megabytes the connection to Drive allows. They are
as good as the copy in her document and no better. Put the real file in and run
it again: `tilt-03`, `tilt-04`, `harvest-hub-06`, `nha-06`, `nha-08`, `nha-09`.
`tilt-02` is her sharp drawing of September with the colours she gave it since.

`assets/parse_docx.py` is how the captions got here: a DOCX export carries
every embedded picture **in document order**, which is what matches each
caption to the picture it belongs to.

## Why the pictures are there before the thumb is

They were not, at first. The markup offered two sizes of each picture and
never said how wide the picture is *drawn*, and a browser that is not told
assumes the whole width of the screen. A phone was fetching the 1000px cover
for a square of 113, seven times over. That line is `sizes`: it lives at the
top of `build-site.py` as `COVER` and `PLATE` (a pair works out its own in
`level()`), and if the grid or the page width ever changes, they change with
it.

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
  It is 2560 pixels wide for a laptop and 1088 for a phone (`-sm`), one for
  each point of the screen. It starts when it comes into the window and stops
  when it leaves, so a drawing that builds itself is seen from its first line
  (`assets/js/film.js`).
  Its white is the colour of the page, and the file has to say that its greys
  are sRGB. Encoded the usual way they are marked `bt709`, and a Mac draws those
  a little lighter than the same grey in a picture: the film then sits in a
  faint pale box. With ffmpeg: `-color_primaries bt709 -color_trc iec61966-2-1
  -colorspace bt709`.
- On the home page the pictures the window opens on come first, and the field
  shows as soon as they are here; the others land while it is already moving.

Measured at phone size: at 12 Mbit/s the field is ready before the signature
has gone, the index is complete in 0.4 seconds and a project opened cold shows
its first picture in 0.7; at 2.5 Mbit/s, 1.3 and 3 seconds. Coming from the
index that first picture is already here.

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

## From an index to a page

The square that is tapped grows into the first picture of the project, and
goes back into its place on the return. It is the browser's own page
transition: both pages say they take part (`@view-transition` in `works.css`),
and the two pictures carry the same name. `assets/js/opening.js` gives the name
to the right cover, because only one at a time may have it. A browser that
does not know the idea just opens the page, and so does one that has been
asked for less motion. The home page takes no part: its first frame belongs to
the signature.

The explorations do the same from theirs.

Every page therefore opens on the picture of its cover. Where that one is a
square or a portrait (`nhà`, `harvest hub`, the photographs of the
explorations) it would be taller than a laptop's window on its own, so it
stands beside others, first of the row; on a phone it is still one picture,
then the words, then the others.

Pictures side by side are always as tall as each other: each takes the width
its shape asks for (`level()` in `assets/build-site.py`).

## A drawing, close up

`assets/js/closer.js`. Any picture on a project page opens on a tap at a size
that can be read: it fills the height of the screen and is never less than
about twice what it was. The point under the finger stays under the finger, a
finger or the mouse moves it, and a tap, the cross or Escape puts it back.

It asks for the file that has a point for every point of the screen at that
size: often a larger one than the page itself ever uses (`data-near`, up to
eight thousand pixels for the longest drawings).

A film made from one of her drawings (`house-in-common-07`: in it the warm and
the cool air have no outline and stronger colours, in the drawing they are as
she made them) opens that drawing in the same way: the still and the film carry the same name, and `film()` in
`assets/build-site.py` writes down where the drawing is.

## How the field moves

`assets/js/gallery.js`. Prints on a table, one over the other. Each plate lives
inside a tile larger than the window, and every frame its position is folded
back into that tile, so the field seams up beyond the edge of the screen.

There are three depths. The drawings that are whole sheets of paper lie at the
bottom, since they would hide what is under them, with some of the other
drawings; the models and the renders lie on top. The nearer ones go a little
faster and are a little larger, so the pictures pass slowly over one another.
Within a depth none touches another.

Which picture is where is new at every visit. A hundred throws or so are made
before the signature starts, each is looked at as it will be over the next
minute and a half, and the best is kept (`worth()`): some pictures over others,
none buried, no large hole in the window, no drawing over another drawing,
because lines on lines cannot be read.

The field travels by itself, a little faster on a laptop than on a phone, in a
direction drawn at every visit, and keeps bending slightly one way and the
other. A hand can take hold of it whenever it likes: the picture under the hand
stays under it, whatever its depth. When it lets go the field runs on, and
keeps the way it was sent.

The numbers to turn are in `TUNE`, at the top:

    size      a plate's side: so many px plus a share of the window
    range     the least and the most that can be
    phone     on a phone, a share of the screen's width instead
    depth     how fast each depth goes, against the nearest
    near      and how large it is
    full      how much of the table they would cover laid out: phone, laptop
    speed     px a second when nobody is touching, plus a share of the window
    turn      how fast it may wander off its line
    glide     seconds a push takes to die down
    grain     source pixels per css pixel, at least

Want it busier, with more on top of one another? Raise `full`. Want more empty
space? Lower it.

A plate is never shown wider than its largest file / `TUNE.grain`, so a small
original sits smaller rather than being blown up soft.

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

Drag it, and what is held stays under the hand point for point. Two fingers on
a trackpad, a wheel, the arrow keys. Click or tap a plate to open it full size:
where a cut-out is empty, it is the one beneath that opens;
Escape, the cross, or a click outside closes it. A pointer that is only passing
over does nothing at all: nothing moves towards it, nothing fades.

Tabbing moves between plates, and the focused one is carried to the middle of
the field and waits there.

Anyone who has asked their system to reduce motion doesn't get the automatic
drift: the field only moves when they move it.
