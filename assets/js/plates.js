/* The plates on the field — the pictures from Anna's "welcome page pics".

   Most are cut out, so they lie over one another without each bringing its
   own white rectangle. The few that are whole sheets go underneath.

   Adding one: a line in assets/originals.json and one in WELCOME
   (assets/content.py), then make-pictures.py and build-site.py. `light` lists
   the widths there are of it in assets/img/r; a plate is never shown wider
   than the last of them / TUNE.grain. */
window.PLATES = [
  { src: "assets/img/w-drawing-2.jpg", w: 1100, h:  812, kind: "draw", light: [560, 840, 1200, 2270], title: "site plan" },
  { src: "assets/img/w-drawing-3.webp", w: 1100, h: 1036, kind: "draw", light: [560, 840, 1200, 1563], title: "roof detail" },
  { src: "assets/img/w-drawing-4.webp", w: 1100, h:  935, kind: "draw", light: [560, 840, 1169], title: "second floor sketch" },
  { src: "assets/img/w-drawing-5.webp", w:  552, h: 1100, kind: "draw", light: [560, 843], title: "massing studies" },
  { src: "assets/img/w-drawing-6.jpg", w: 1100, h:  668, kind: "draw", light: [560, 840, 1200, 2036], title: "render" },
  { src: "assets/img/w-drawing-7.jpg", w: 1100, h:  921, kind: "draw", light: [560, 840, 1219], title: "render" },
  { src: "assets/img/w-drawing-8.webp", w: 1100, h:  707, kind: "draw", light: [560, 840, 1200, 1390], title: "boats on the delta" },
  { src: "assets/img/w-ricefields.webp", w: 1100, h:  460, kind: "draw", light: [560, 840, 1200, 1504], title: "rice fields" },
  { src: "assets/img/w-simple-plan.webp", w: 1100, h: 1092, kind: "draw", light: [560, 840, 1200, 2400], title: "plan" },
  { src: "assets/img/w-model-1.webp", w: 1100, h:  868, kind: "photo", light: [560, 840, 1200, 2304], title: "physical model" },
  { src: "assets/img/w-model-2.webp", w: 1100, h:  710, kind: "photo", light: [560, 840, 1278], title: "physical model" },
  { src: "assets/img/w-model-3.webp", w: 1100, h:  663, kind: "photo", light: [560, 840, 1200, 2290], title: "physical model" },
  { src: "assets/img/w-model-4.webp", w:  746, h: 1099, kind: "photo", light: [560, 840, 1197], title: "physical model" },
  { src: "assets/img/w-model-5.webp", w: 1100, h: 1056, kind: "photo", light: [560, 840, 1200, 1806], title: "physical model" },
  { src: "assets/img/w-model-6.webp", w: 1100, h:  830, kind: "photo", light: [560, 840, 1171], title: "wall section model" },
  { src: "assets/img/w-drawing-1.jpg", w: 1100, h:  444, kind: "draw", light: [560, 840, 1200, 2306], title: "module plans" },
];

window.PLATES_SPARE = [];
