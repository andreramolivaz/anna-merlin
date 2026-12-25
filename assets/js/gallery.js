/* =========================================================================
   The field.

   The plates lie on one endless sheet, each in a place of its own with the
   same air around it: none ever covers another, and a photograph always has
   drawings for neighbours. Every frame each plate's position is folded back
   into a tile larger than the window, so the sheet seams up beyond the edge
   of the screen and has no beginning and no end.

   It travels by itself, slowly, in a direction drawn afresh at every visit.
   A hand can take hold of it at any moment, and when it lets go the sheet
   carries on from there. A pointer that is only passing over changes nothing.
   ========================================================================= */

(() => {
  const stage    = document.getElementById("stage");
  const readout  = document.getElementById("readout");
  const lens     = document.getElementById("lens");
  const lensImg  = document.getElementById("lens-img");
  const lensCap  = document.getElementById("lens-cap");
  const lensShut = document.getElementById("lens-close");

  if (!stage || !window.PLATES) return;

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const TUNE = {
    size:  [120, 0.112],   /* a plate's side: so many px, plus this much of the window */
    range: [230, 400],     /* and never outside these                                  */
    phone: 0.56,           /* on a phone, this much of the screen's width              */
    air:   0.44,           /* the space around a plate, against its side               */
    speed: [14, 0.008],    /* px a second when nobody is touching: 17 on a phone, 24 on a laptop */
    turn:  0.08,           /* how fast it may wander off its line, radians a second    */
    glide: 0.45,           /* seconds a push takes to die down                         */
    grain: 1.7             /* source pixels per css pixel, at least                    */
  };

  /* ---------------------------------------------------------- the field */

  const plates  = [];
  const columns = [];
  let bars = document.querySelector('meta[name="theme-color"]');
  let tileW = 0, tileH = 0;
  let speed = 0;

  /* Every plate covers the same area whatever its shape, so none shouts over
     the others: a long section comes out wide and low, a tower narrow and
     tall. Not every file has the same resolution, and none is shown wider
     than its own pixels can carry. */
  function layout() {
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const side = vw < 760
      ? vw * TUNE.phone
      : Math.min(TUNE.range[1],
                 Math.max(TUNE.range[0], TUNE.size[0] + vw * TUNE.size[1]));
    const air = side * TUNE.air;

    speed = reduced ? 0 : TUNE.speed[0] + vw * TUNE.speed[1];

    let maxW = 0, maxH = 0;

    for (const p of plates) {
      const shape = p.item.w / p.item.h;
      p.w = Math.min(side * Math.sqrt(shape), p.item.w / TUNE.grain);
      p.h = p.w / shape;
      p.el.style.width = p.w + "px";
      p.img.sizes = p.light.sizes = Math.ceil(p.w) + "px";
      maxW = Math.max(maxW, p.w);
      maxH = Math.max(maxH, p.h);
    }

    /* Columns of plates, one under the other with the same gap between. The
       tile has to clear the window by a whole plate on both axes, which is
       what keeps the seam off the screen: on a very wide or very tall one
       the gaps open up until it does. */
    const wide = columns.map((c) => Math.max(...c.map((p) => p.w)));
    const high = columns.map((c) => c.reduce((n, p) => n + p.h, 0));
    const gapX = Math.max(air, (vw + maxW + 40 - wide.reduce((n, w) => n + w, 0)) /
                               columns.length);

    tileW = 0;
    tileH = Math.max(vh + maxH + 40,
                     ...columns.map((c, i) => high[i] + c.length * air));

    columns.forEach((c, i) => {
      const gapY = (tileH - high[i]) / c.length;
      let y = c.start * tileH;
      for (const p of c) {
        p.bx = tileW + (wide[i] - p.w) * p.slip;
        p.by = y;
        y += p.h + gapY;
      }
      tileW += wide[i] + gapX;
    });
  }

  function shuffled(list) {
    const out = list.slice();
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  }

  /* Dealt like a chessboard: photographs and renders on one colour, line
     drawings on the other. Which one lands where is new at every visit; that
     the page is balanced is not left to chance. */
  function dealt() {
    const solid = (it) => it.kind === "photo" || it.title === "render";
    const heaps = [shuffled(window.PLATES.filter(solid)),
                   shuffled(window.PLATES.filter((it) => !solid(it)))];
    const n = window.PLATES.length;
    const cols = Math.max(3, Math.round(Math.sqrt(n)));
    const out = Array.from({ length: cols }, () => []);

    for (let i = 0; i < n; i++) {
      const c = i % cols, r = Math.floor(i / cols), want = (c + r) % 2;
      out[c].push((heaps[want].length ? heaps[want] : heaps[1 - want]).pop());
    }
    return out;
  }

  function build() {
    const frag = document.createDocumentFragment();

    const place = (item) => {
      const el = document.createElement("button");
      el.className = "plate";
      el.type = "button";
      el.dataset.kind = item.kind;
      el.dataset.plate = plates.length;
      el.setAttribute("aria-label", `${label(item)}. Open full view`);

      const img = document.createElement("img");
      /* Two sizes on offer, and the browser picks: the small copy sits beside
         the full one, whatever the extension. */
      const dot = item.src.lastIndexOf(".");
      const small = item.src.slice(0, dot) + "-sm" + item.src.slice(dot);
      /* Held back, not loaded. The signature writes on an idle page and the
         plates start arriving once the pen is down — see the bottom of the
         file. Sources sit in data- until then. */
      img.dataset.src = small;
      img.dataset.srcset = `${small} 720w, ${item.src} ${item.w}w`;
      img.alt = "";
      img.width = item.w;
      img.height = item.h;
      img.decoding = "async";
      img.fetchPriority = "low";   /* never ahead of the stylesheet or the intro */
      img.draggable = false;

      /* The same picture as AVIF, at the widths it exists in: half the
         weight, and the browser falls back to the img by itself. Held back
         in data- like everything else here. */
      const stem  = item.src.slice(item.src.lastIndexOf("/") + 1, dot);
      const light = document.createElement("source");
      light.type = "image/avif";
      light.dataset.srcset = (item.light || [])
        .map((w) => `assets/img/r/${stem}-${w}.avif ${w}w`).join(", ");

      const pic = document.createElement("picture");
      pic.append(light, img);
      el.appendChild(pic);
      frag.appendChild(el);

      const p = { el, img, light, item, slip: Math.random(),
                  w: 0, h: 0, bx: 0, by: 0 };
      plates.push(p);
      return p;
    };

    dealt().forEach((heap) => {
      const column = heap.map(place);
      column.start = Math.random();
      columns.push(column);
    });

    stage.appendChild(frag);
  }

  /* ------------------------------------------------------------- motion */

  const s = {
    x: 0, y: 0,                                  /* where the sheet is         */
    heading: Math.random() * Math.PI * 2,        /* where it is going          */
    turn: 0, turnTo: 0, turnFor: 0,
    pace: 0,                                     /* 0 to 1: it sets off softly */
    vx: 0, vy: 0,                                /* what a push left behind    */
    goX: 0, goY: 0,                              /* still to go: wheel, arrows */
    rest: 0,                                     /* no drift until then        */
    held: false, hand: 0, moved: 0, pressed: null, trail: [],
    last: 0
  };

  /* The seam is pushed out by a whole plate: by the time one jumps, it is
     already fully past the left edge, so the sheet never visibly stitches. */
  function wrap(v, size, span) {
    const m = (v + span) % size;
    return (m < 0 ? m + size : m) - span;
  }

  /* somewhere new every time, but always with a photograph near the middle */
  function begin() {
    const some = plates.filter((p) => p.item.kind === "photo" ||
                                      p.item.title === "render");
    const p = some[Math.floor(Math.random() * some.length)] || plates[0];
    const near = (size) => size * (0.38 + Math.random() * 0.24);
    s.x = near(window.innerWidth)  - p.bx - p.w / 2;
    s.y = near(window.innerHeight) - p.by - p.h / 2;
  }

  function frame(now) {
    /* seconds, not frames: the same pace on a screen that draws twice as
       often. A tab that has been away does not leap ahead. */
    const dt = Math.min((now - s.last) / 1000, 0.05) || 0;
    s.last = now;
    requestAnimationFrame(frame);

    /* Nothing moves while the signature is writing. Sixteen transformed
       elements per frame is real work, and on the main thread it is the
       same work the animation needs. */
    if (document.documentElement.classList.contains("intro-up")) return;

    /* the browser's own bars, where they follow the page: brown with the
       signature, paper from here on */
    if (bars) {
      bars.content = getComputedStyle(document.documentElement)
        .getPropertyValue("--paper").trim();
      bars = null;
    }

    const still = s.held || now < s.rest ||
                  lens.classList.contains("is-open");

    if (still) {
      s.pace = 0;
    } else {
      s.pace += (1 - s.pace) * (1 - Math.exp(-dt / 0.7));

      /* it keeps bending a little, one way and then the other, so the path is
         never the same and never a straight line */
      s.turnFor -= dt;
      if (s.turnFor <= 0) {
        s.turnFor = 5 + Math.random() * 7;
        s.turnTo = (Math.random() * 2 - 1) * TUNE.turn;
      }
      s.turn += (s.turnTo - s.turn) * (1 - Math.exp(-dt / 1.5));
      s.heading += s.turn * dt;
      s.x += Math.cos(s.heading) * speed * s.pace * dt;
      s.y += Math.sin(s.heading) * speed * s.pace * dt;
    }

    if (!s.held) {
      const fade = Math.exp(-dt / TUNE.glide);
      s.x += s.vx * TUNE.glide * (1 - fade);
      s.y += s.vy * TUNE.glide * (1 - fade);
      s.vx *= fade;
      s.vy *= fade;
    }

    const part = 1 - Math.exp(-dt / 0.06);
    s.x += s.goX * part;
    s.y += s.goY * part;
    s.goX -= s.goX * part;
    s.goY -= s.goY * part;

    draw();
  }

  function draw() {
    for (const p of plates) {
      const x = wrap(p.bx + s.x, tileW, p.w);
      const y = wrap(p.by + s.y, tileH, p.h);
      p.el.style.transform =
        `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0)`;
    }
  }

  /* ------------------------------------------------------------ controls */

  /* The sheet stays under the hand that holds it, point for point. */
  stage.addEventListener("pointermove", (e) => {
    if (!s.held || e.pointerId !== s.hand) return;      /* one hand at a time */
    const was = s.trail[s.trail.length - 1];
    const dx = e.clientX - was.x;
    const dy = e.clientY - was.y;
    s.x += dx;
    s.y += dy;
    s.moved += Math.abs(dx) + Math.abs(dy);
    s.trail.push({ x: e.clientX, y: e.clientY, t: e.timeStamp });
    while (s.trail.length > 2 && e.timeStamp - s.trail[0].t > 100) s.trail.shift();
  });

  stage.addEventListener("pointerdown", (e) => {
    if (e.button !== 0 || s.held) return;
    s.held = true;
    s.hand = e.pointerId;
    s.moved = 0;
    s.vx = s.vy = s.goX = s.goY = 0;
    s.trail = [{ x: e.clientX, y: e.clientY, t: e.timeStamp }];
    /* Pointer capture delivers the click to the stage rather than to the
       plate, so the pressed plate has to be remembered here. */
    s.pressed = e.target.closest(".plate");
    stage.classList.add("is-dragging");
    stage.setPointerCapture(e.pointerId);
    if (stage.contains(document.activeElement)) document.activeElement.blur();
  });

  /* a press neither selects anything nor leaves the focus on a plate */
  stage.addEventListener("mousedown", (e) => e.preventDefault());

  /* Let go in movement, it runs on and keeps the way it was sent; let go
     after a pause, it stays, and then sets off again. */
  function release(e) {
    if (!s.held || e.pointerId !== s.hand) return;
    s.held = false;
    s.pressed = null;
    stage.classList.remove("is-dragging");
    const a = s.trail[0], b = s.trail[s.trail.length - 1];
    if (s.moved < 7 || b.t - a.t < 8 || e.timeStamp - b.t > 80) return;
    const cap = (v) => Math.max(-2600, Math.min(2600, v));
    s.vx = cap((b.x - a.x) / (b.t - a.t) * 1000);
    s.vy = cap((b.y - a.y) / (b.t - a.t) * 1000);
    if (Math.hypot(s.vx, s.vy) > 60) steer(s.vx, s.vy);
  }

  function steer(dx, dy) {
    s.heading = Math.atan2(dy, dx);
    s.turn = s.turnTo = 0;
    s.turnFor = 4;
  }

  stage.addEventListener("pointerup", (e) => {
    /* a drag is not a click */
    const el = e.pointerId === s.hand && s.moved < 7 ? s.pressed : null;
    release(e);
    if (el) open(+el.dataset.plate);
  });

  stage.addEventListener("pointercancel", release);

  /* two fingers on a trackpad, or a wheel; a pinch is left to the browser */
  stage.addEventListener("wheel", (e) => {
    if (e.ctrlKey) return;
    e.preventDefault();
    const unit = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? window.innerHeight : 1;
    const dx = -e.deltaX * unit, dy = -e.deltaY * unit;
    s.goX += dx;
    s.goY += dy;
    if (Math.hypot(dx, dy) > 3) steer(dx, dy);
    s.rest = performance.now() + 160;
  }, { passive: false });

  window.addEventListener("keydown", (e) => {
    const step = 120;
    if (e.key === "ArrowLeft")  s.goX += step;
    if (e.key === "ArrowRight") s.goX -= step;
    if (e.key === "ArrowUp")    s.goY += step;
    if (e.key === "ArrowDown")  s.goY -= step;
  });

  /* ---------------------------------------------------------- caption */

  /* A plate on the welcome field carries only what it is. Where a plate
     does name its project and year, those are shown under it; the field
     works either way, so neither has to be filled in to add a picture. */
  function caption(item) {
    if (!item.project) return `<b>${item.title}</b>`;
    return `<b>${item.title}</b><br>${item.project}` +
           (item.year ? ` <span>·</span> ${item.year}` : "");
  }

  function label(item) {
    return item.project ? `${item.title} — ${item.project}` : item.title;
  }

  /* -------------------------------------------------------- full view */

  let lastFocus = null;

  function open(i, byKey) {
    const p = plates[i];
    /* at full size, as AVIF if that is what this browser has been taking */
    const here = p.el.querySelector("img").currentSrc;
    lensImg.src = /\.avif$/.test(here)
      ? here.replace(/-\d+\.avif$/, `-${p.item.w}.avif`) : p.item.src;
    lensImg.alt = label(p.item);
    /* the same courtesy in full view: never shown wider than it really is.
       As a custom property, so the stylesheet can still cap it to the
       viewport — an inline max-width would win and overflow a phone. */
    lensImg.style.setProperty("--natural", Math.min(p.item.w, 1200) + "px");
    lensImg.dataset.kind = p.item.kind;
    lensCap.innerHTML = caption(p.item);
    lens.classList.add("is-open");
    lens.setAttribute("aria-hidden", "false");
    lastFocus = byKey ? document.activeElement : null;
    lensShut.focus();
  }

  function close() {
    lens.classList.remove("is-open");
    lens.setAttribute("aria-hidden", "true");
    /* back to the plate it was opened from, for whoever goes by keyboard */
    if (lastFocus) lastFocus.focus(); else lensShut.blur();
  }

  /* Someone on a keyboard cannot chase a plate that is off screen, so the
     sheet brings it to the middle and waits there. */
  stage.addEventListener("focusin", (e) => {
    const el = e.target.closest(".plate");
    if (!el || s.held || !el.matches(":focus-visible")) return;
    const p = plates[+el.dataset.plate];
    stage.scrollTo(0, 0);         /* the browser had its own idea of how */
    s.goX = window.innerWidth  / 2 - p.w / 2 - wrap(p.bx + s.x, tileW, p.w);
    s.goY = window.innerHeight / 2 - p.h / 2 - wrap(p.by + s.y, tileH, p.h);
    s.rest = Infinity;
    readout.innerHTML = caption(p.item);
    readout.classList.add("is-on");
  });

  stage.addEventListener("focusout", (e) => {
    if (!e.target.closest(".plate")) return;
    readout.classList.remove("is-on");
    if (s.rest === Infinity) s.rest = 0;
  });

  /* Enter and space on a focused plate: e.detail is 0 only when the click
     did not come from a pointer. */
  stage.addEventListener("click", (e) => {
    if (e.detail !== 0) return;
    const el = e.target.closest(".plate");
    if (el) open(+el.dataset.plate, true);
  });

  lensShut.addEventListener("click", close);
  lens.addEventListener("click", (e) => { if (e.target === lens) close(); });
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && lens.classList.contains("is-open")) close();
  });

  /* ------------------------------------------------------------- start */

  build();
  layout();
  begin();
  draw();
  requestAnimationFrame(frame);

  let settle;
  window.addEventListener("resize", () => {
    clearTimeout(settle);
    settle = setTimeout(layout, 180);
  });

  /* Fetching the plates is what used to make the signature stutter, and
     waiting for them first is what left the screen brown for seconds. So
     neither: the writing starts at once on an idle page, and the plates are
     asked for only once the pen has finished the last letter. The holding,
     erasing and fading that follow cover the wait. */
  const imgs = [...stage.querySelectorAll("img")];
  let left = imgs.length;
  let fetching = false;
  let shown = false;

  function reveal() {
    if (shown) return;
    shown = true;
    stage.classList.add("is-ready");
    document.dispatchEvent(new Event("field:ready"));   /* see ahead.js */
  }

  function fetchPlates() {
    if (fetching) return;
    fetching = true;
    if (!left) return reveal();
    imgs.forEach((img) => {
      const tick = () => { if (--left <= 0) reveal(); };
      img.addEventListener("load", tick, { once: true });
      img.addEventListener("error", tick, { once: true });
      const light = img.previousElementSibling;
      if (light.dataset.srcset) light.srcset = light.dataset.srcset;
      img.srcset = img.dataset.srcset;
      img.src = img.dataset.src;
    });
    /* however slow the line, the field does not stay invisible forever */
    setTimeout(reveal, 8000);
  }

  document.addEventListener("intro:written", fetchPlates, { once: true });

  /* no intro on this page, or it has already been and gone */
  if (!document.getElementById("intro") ||
      !document.documentElement.classList.contains("intro-up")) {
    fetchPlates();
  }
})();
