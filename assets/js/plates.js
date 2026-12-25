/* The plates on the field — the pictures from Anna's "welcome page pics".

   Most carry real transparency, so they lie over one another the way
   tracing paper does rather than each bringing its own white rectangle.
   The few that are whole rectangles stay as they are.

   Adding one: drop the file in assets/img, run assets/make-small.py and
   assets/make-responsive.py, and add a line here with its true pixel size —
   a plate is never shown wider than w / TUNE.grain. `light` lists the
   widths there are of it in assets/img/r. */
window.PLATES = [
  { src: "assets/img/w-drawing-2.jpg", w: 1100, h:  812, kind: "draw", light: [560, 1100], title: "site plan" },
  { src: "assets/img/w-drawing-3.webp", w: 1100, h: 1051, kind: "draw", light: [560, 1100], title: "roof detail" },
  { src: "assets/img/w-drawing-4.webp", w: 1100, h:  941, kind: "draw", light: [560, 1100], title: "second floor sketch" },
  { src: "assets/img/w-drawing-5.webp", w:  573, h: 1100, kind: "draw", light: [573], title: "massing studies" },
  { src: "assets/img/w-drawing-6.jpg", w: 1100, h:  668, kind: "draw", light: [560, 1100], title: "render" },
  { src: "assets/img/w-drawing-7.jpg", w: 1100, h:  921, kind: "draw", light: [560, 1100], title: "render" },
  { src: "assets/img/w-drawing-8.webp", w:  825, h: 1100, kind: "draw", light: [560, 825], title: "boats on the delta" },
  { src: "assets/img/w-ricefields.webp", w: 1100, h:  520, kind: "draw", light: [560, 1100], title: "rice fields" },
  { src: "assets/img/w-simple-plan.webp", w: 1100, h:  825, kind: "draw", light: [560, 1100], title: "plan" },
  { src: "assets/img/w-model-1.webp", w: 1100, h:  868, kind: "photo", light: [560, 1100], title: "physical model" },
  { src: "assets/img/w-model-2.webp", w: 1100, h:  710, kind: "photo", light: [560, 1100], title: "physical model" },
  { src: "assets/img/w-model-3.webp", w: 1100, h:  663, kind: "photo", light: [560, 1100], title: "physical model" },
  { src: "assets/img/w-model-4.webp", w:  746, h: 1100, kind: "photo", light: [560, 746], title: "physical model" },
  { src: "assets/img/w-model-5.webp", w: 1100, h: 1056, kind: "photo", light: [560, 1100], title: "physical model" },
  { src: "assets/img/w-model-6.webp", w: 1100, h:  825, kind: "photo", light: [560, 1100], title: "wall section model" },
  { src: "assets/img/w-drawing-1.jpg", w: 1100, h:  444, kind: "draw", light: [560, 1100], title: "module plans" },
];

window.PLATES_SPARE = [];
