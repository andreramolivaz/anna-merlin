/* The plates on the field.

   Most of the drawings are png with real transparency, so they lie over
   one another the way tracing paper does rather than each carrying its
   own white rectangle. Photographs stay jpg: keying a photograph would
   eat into the picture wherever it happened to be pale.

   'kind' now only chooses the wording of the caption.

   Adding one: drop the file in assets/img and add a line here with its
   true pixel size — a plate is never shown wider than w / TUNE.grain. */
window.PLATES = [
  { src: "assets/img/bloom-sketch-2nd.webp", w: 1100, h:  930, kind: "draw",  project: "bloom on spring",   year: "2024",  title: "second floor sketch" },
  { src: "assets/img/bloom-sketch-mushrooms.webp", w:  469, h: 1100, kind: "draw",  project: "bloom on spring",   year: "2024",  title: "mushroom studies" },
  { src: "assets/img/harvest-model-hand.jpg", w: 1200, h:  725, kind: "photo", project: "harvest hub",       year: "2024",  title: "physical model in hand" },
  { src: "assets/img/harvest-greenhouse.jpg", w:  800, h: 1156, kind: "photo", project: "harvest hub",       year: "2024",  title: "the greenhouse, model" },
  { src: "assets/img/nha-render.jpg",        w: 1200, h: 1189, kind: "photo", project: "nhà",               year: "2025",  title: "the floating village" },
  { src: "assets/img/nha-siteplan.jpg",      w: 1200, h:  913, kind: "photo", project: "nhà",               year: "2025",  title: "site plan" },
  { src: "assets/img/nha-modules.webp",      w: 1100, h:  434, kind: "draw",  project: "nhà",               year: "2025",  title: "module plans" },
  { src: "assets/img/nha-sketch-ricefields.webp", w: 1100, h:  457, kind: "draw",  project: "nhà",               year: "2025",  title: "rice fields" },
  { src: "assets/img/nha-sketch-boats.webp", w: 1100, h:  702, kind: "draw",  project: "nhà",               year: "2025",  title: "boats on the delta" },
  { src: "assets/img/knot-model.jpg",        w: 1200, h: 1141, kind: "photo", project: "knot",              year: "2025",  title: "physical model" },
  { src: "assets/img/knot-groundplan.webp",  w:  681, h:  686, kind: "draw",  project: "knot",              year: "2025",  title: "ground plan" },
  { src: "assets/img/knot-section-a.webp",   w: 1100, h:  325, kind: "draw",  project: "knot",              year: "2025",  title: "section a-a" },
  { src: "assets/img/harvest-concept.webp",  w:  442, h: 1100, kind: "draw",  project: "harvest hub",       year: "2024",  title: "concept plans" },
  { src: "assets/img/harvest-diagram.jpg",   w:  377, h:  311, kind: "draw",  project: "harvest hub",       year: "2024",  title: "sketch: light and ventilation" },
  { src: "assets/img/nha-elevations.webp",   w: 1100, h:  373, kind: "draw",  project: "nhà",               year: "2025",  title: "module elevations" },
  { src: "assets/img/knot-roofplan.webp",    w:  681, h:  686, kind: "draw",  project: "knot",              year: "2025",  title: "roof plan" },
];

/* Held back, not deleted. Move a line up to bring one onto the field. */
window.PLATES_SPARE = [
  { src: "assets/img/harvest-sectioncut.webp", w: 1100, h:  471, kind: "draw",  project: "harvest hub",       year: "2024",  title: "perspective section cut" },
  { src: "assets/img/harvest-axon.webp",     w:  769, h: 1080, kind: "draw",  project: "harvest hub",       year: "2024",  title: "sketch of the mezzanine" },
  { src: "assets/img/nha-structure.webp",    w:  202, h:  242, kind: "draw",  project: "nhà",               year: "2025",  title: "floating structure" },
  { src: "assets/img/harvest-column.jpg",    w:  678, h:  375, kind: "photo", project: "harvest hub",       year: "2024",  title: "column detail" },
];
