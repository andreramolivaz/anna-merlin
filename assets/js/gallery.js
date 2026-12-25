/* =========================================================================
   The field.

   Prints on a table, one over the other. There are three depths: drawings lie
   underneath, models and renders on top, and the nearer ones go a little
   faster, so the pictures pass slowly over one another. Within one depth none
   touches another. Every frame each plate's position is folded back into a
   tile larger than the window, so the field seams up beyond the edge of the
   screen and has no beginning and no end.

   It travels by itself, slowly, in a direction drawn afresh at every visit.
   A hand can take hold of it at any moment, and when it lets go the field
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
    phone: 0.55,           /* on a phone, this much of the screen's width              */
    depth: [0.78, 0.89, 1],    /* how fast each depth goes, against the nearest        */
    near:  [0.92, 0.96, 1.06], /* and how large                                        */
    full:  [0.66, 0.58],   /* how much of the table they would cover laid out: phone, laptop */
    speed: [14, 0.008],    /* px a second when nobody is touching: 17 on a phone, 24 on a laptop */
    turn:  0.08,           /* how fast it may wander off its line, radians a second    */
    glide: 0.45,           /* seconds a push takes to die down                         */
    grain: 1.7             /* source pixels per css pixel, at least                    */
  };

  /* ---------------------------------------------------------- the field */

  const plates = [];
  let bars = document.querySelector('meta[name="theme-color"]');
  let tileW = 0, tileH = 0;
  let speed = 0;

  const last  = (list) => list[list.length - 1];
  const solid = (it) => it.kind === "photo" || it.title === "render";

  /* Every plate covers about the same area whatever its shape, so none shouts
     over the others: a long section comes out wide and low, a tower narrow
     and tall. Not every file has the same resolution, and none is shown wider
     than its own pixels can carry. */
  function layout() {
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const side = vw < 760
      ? vw * TUNE.phone
      : Math.min(TUNE.range[1],
                 Math.max(TUNE.range[0], TUNE.size[0] + vw * TUNE.size[1]));

    speed = reduced ? 0 : TUNE.speed[0] + vw * TUNE.speed[1];

    let maxW = 0, maxH = 0, area = 0;

    for (const p of plates) {
      const shape = p.item.w / p.item.h;
      p.w = Math.min(side * TUNE.near[p.depth] * Math.sqrt(shape),
                     (last(p.item.light) || p.item.w) / TUNE.grain);
      p.h = p.w / shape;
      p.el.style.width = p.w + "px";
      p.img.sizes = p.light.sizes = Math.ceil(p.w) + "px";
      maxW = Math.max(maxW, p.w);
      maxH = Math.max(maxH, p.h);
      area += p.w * p.h;
    }

    /* A tile shaped like the window, as large as the pictures ask for. It has
       to clear the window by a whole plate on both axes, which is what keeps
       the seam off the screen. */
    const room = area / TUNE.full[vw < 760 ? 0 : 1];
    tileW = Math.max(vw + maxW + 40, Math.sqrt(room * vw / vh));
    tileH = Math.max(vh + maxH + 40, room / tileW);

    for (const p of plates) {
      p.bx = p.nx * tileW;
      p.by = p.ny * tileH;
    }
  }

  function shuffled(list) {
    const out = list.slice();
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  }

  /* Three heaps, from the bottom up: the drawings that are whole sheets of
     paper, which would hide what is under them, and a few of the others; the
     rest of the drawings and some models; the models and the renders. Which
     one ends where is new at every visit. */
  function dealt() {
    const whole = (it) => /\.jpe?g$/.test(it.src);
    const lines = shuffled(window.PLATES.filter((it) => !solid(it) && !whole(it)));
    const sheets = window.PLATES.filter((it) => !solid(it) && whole(it));
    const things = shuffled(window.PLATES.filter(solid));
    const third = Math.round(window.PLATES.length / 3);
    const under = shuffled(sheets.concat(
      lines.splice(0, Math.max(0, third - sheets.length))));
    const over = things.splice(0, third);
    return [under, shuffled(lines.concat(things)), over];
  }

  function build() {
    const frag = document.createDocumentFragment();

    const place = (item, depth) => {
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

      plates.push({ el, img, light, item, depth,
                    nx: 0, ny: 0, w: 0, h: 0, bx: 0, by: 0 });
    };

    dealt().forEach((heap, depth) => heap.forEach((item) => place(item, depth)));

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
    grip: 1,                                     /* the pace of what is held   */
    last: 0
  };

  /* The seam is pushed out by a whole plate: by the time one jumps, it is
     already fully past the left edge, so the field never visibly stitches. */
  function wrap(v, size, span) {
    const m = (v + span) % size;
    return (m < 0 ? m + size : m) - span;
  }

  /* where a plate is, when the nearest ones have come as far as this */
  const at = (p, x, y) => [wrap(p.bx + x * TUNE.depth[p.depth], tileW, p.w),
                           wrap(p.by + y * TUNE.depth[p.depth], tileH, p.h)];

  /* Thrown on the table: within a depth spread evenly, one depth against the
     others by chance. Points that keep their distance from one another on a
     sheet without edges are a known sequence; it only needs a start. */
  function scatter() {
    const seen = [0, 0, 0];
    const from = seen.map(() => [Math.random(), Math.random(), Math.random() < 0.5]);
    for (const p of plates) {
      const n = seen[p.depth]++, [x, y, flip] = from[p.depth];
      const u = (n * 0.7548777 + (Math.random() - 0.5) * 0.08) % 1;
      const v = (n * 0.5698403 + (Math.random() - 0.5) * 0.08) % 1;
      p.nx = (x + (flip ? 1 - u : u) + 2) % 1;
      p.ny = (y + v + 2) % 1;
      p.bx = p.nx * tileW;
      p.by = p.ny * tileH;
    }
  }

  /* How a throw looks, now and over the next minute and a half: some pictures
     over others, none buried, no great hole in the window; and lines on lines
     are hard to read, so what lies over a drawing had better be a thing. */
  function worth(heading) {
    const vw = window.innerWidth, vh = window.innerHeight;
    const small = vw < 760;
    let score = 0;
    for (const t of reduced ? [0] : [0, 12, 28, 45, 65, 90]) {
      const box = plates.map((p) => {
        const [x, y] = at(p, s.x + Math.cos(heading) * speed * t,
                             s.y + Math.sin(heading) * speed * t);
        return [x, y, x + p.w, y + p.h];
      });
      const weight = t ? 1 : 2;
      const cover = plates.map(() => 0);
      let pairs = 0;
      for (let i = 0; i < plates.length; i++) {
        const a = box[i];
        const inside = Math.max(0, Math.min(a[2], vw) - Math.max(a[0], 0)) *
                       Math.max(0, Math.min(a[3], vh) - Math.max(a[1], 0));
        if (inside < plates[i].w * plates[i].h * 0.3) continue;
        for (let j = i + 1; j < plates.length; j++) {
          const b = box[j];
          const w = Math.min(a[2], b[2]) - Math.max(a[0], b[0]);
          const h = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
          if (w <= 0 || h <= 0) continue;
          const part = w * h / Math.min(plates[i].w * plates[i].h,
                                        plates[j].w * plates[j].h);
          if (plates[i].depth === plates[j].depth) { score -= part * 30 * weight; continue; }
          cover[i] += part;
          if (!solid(plates[j].item)) score -= part * 7 * weight;
          else if (part > 0.05 && part < 0.36) pairs++;
        }
      }
      score += Math.min(pairs, small ? 2 : 4) * 1.3 * weight;
      for (const c of cover) if (c > 0.38) score -= (c - 0.38) * 9 * weight;
      /* the window in squares: how many have nothing in them */
      const nx = small ? 4 : 8, ny = small ? 7 : 5;
      let empty = 0;
      for (let gx = 0; gx < nx; gx++) for (let gy = 0; gy < ny; gy++) {
        const x = (gx + 0.5) * vw / nx, y = (gy + 0.5) * vh / ny;
        if (!box.some((b) => x > b[0] && x < b[2] && y > b[1] && y < b[3])) empty++;
      }
      empty /= nx * ny;
      score -= (Math.max(0, empty - 0.55) * 26 + Math.max(0, 0.3 - empty) * 16) * weight;
    }
    return score;
  }

  /* A hundred throws or so, and the best of them is kept: chance decides what
     is where, not whether it is any good. */
  function begin() {
    const near = (size) => size * (0.36 + Math.random() * 0.28);
    let best = null;
    for (let i = 0; i < 140; i++) {
      scatter();
      const some = plates.filter((p) => p.depth && solid(p.item));
      const p = some[Math.floor(Math.random() * some.length)] || plates[0];
      const f = TUNE.depth[p.depth];
      s.x = (near(window.innerWidth)  - p.bx - p.w / 2) / f;
      s.y = (near(window.innerHeight) - p.by - p.h / 2) / f;
      const heading = Math.random() * Math.PI * 2;
      const score = worth(heading);
      if (!best || score > best.score) {
        best = { score, heading, x: s.x, y: s.y, spots: plates.map((q) => [q.nx, q.ny]) };
      }
    }
    plates.forEach((p, i) => {
      [p.nx, p.ny] = best.spots[i];
      p.bx = p.nx * tileW;
      p.by = p.ny * tileH;
    });
    s.x = best.x;
    s.y = best.y;
    s.heading = best.heading;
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
      const [x, y] = at(p, s.x, s.y);
      p.el.style.transform =
        `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0)`;
    }
  }

  /* ------------------------------------------------------------ controls */

  /* Which picture is really under a point. A cut-out has a frame larger than
     what can be seen of it, and through an empty corner it is the one beneath
     that was meant. */
  function under(x, y) {
    const stack = document.elementsFromPoint(x, y)
      .map((el) => el.closest(".plate"))
      .filter((el, i, all) => el && all.indexOf(el) === i);
    return stack.find((el) => seen(plates[+el.dataset.plate], x, y)) ||
           stack[0] || null;
  }

  function seen(p, x, y) {
    if (/\.jpe?g$/.test(p.item.src)) return true;            /* a whole sheet */
    const n = 56;
    if (!p.mask) {
      const c = document.createElement("canvas");
      c.width = c.height = n;
      const g = c.getContext("2d", { willReadFrequently: true });
      if (!g || !p.img.naturalWidth) return true;
      try {
        g.drawImage(p.img, 0, 0, n, n);
        p.mask = g.getImageData(0, 0, n, n).data;
      } catch (_) { return true; }                          /* opened from disk */
    }
    const r = p.el.getBoundingClientRect();
    const i = Math.floor((x - r.left) / r.width * n);
    const j = Math.floor((y - r.top) / r.height * n);
    for (let b = j - 1; b <= j + 1; b++) {
      for (let a = i - 1; a <= i + 1; a++) {
        if (a >= 0 && b >= 0 && a < n && b < n &&
            p.mask[(b * n + a) * 4 + 3] > 24) return true;
      }
    }
    return false;
  }

  /* The picture that is held stays under the hand, point for point, whatever
     its depth; the others follow each at its own pace. */
  stage.addEventListener("pointermove", (e) => {
    if (!s.held || e.pointerId !== s.hand) return;      /* one hand at a time */
    const was = s.trail[s.trail.length - 1];
    const dx = e.clientX - was.x;
    const dy = e.clientY - was.y;
    s.x += dx / s.grip;
    s.y += dy / s.grip;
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
    s.pressed = under(e.clientX, e.clientY);
    s.grip = s.pressed ? TUNE.depth[plates[+s.pressed.dataset.plate].depth] : 1;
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
    s.vx = cap((b.x - a.x) / (b.t - a.t) * 1000 / s.grip);
    s.vy = cap((b.y - a.y) / (b.t - a.t) * 1000 / s.grip);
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
      ? here.replace(/-\d+\.avif$/, `-${last(p.item.light)}.avif`) : p.item.src;
    lensImg.alt = label(p.item);
    /* the same courtesy in full view: never shown wider than it really is.
       As a custom property, so the stylesheet can still cap it to the
       viewport — an inline max-width would win and overflow a phone. */
    lensImg.style.setProperty("--natural",
      Math.min(last(p.item.light) || p.item.w, 1400) + "px");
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
    const [x, y] = at(p, s.x, s.y);
    s.goX = (window.innerWidth  / 2 - p.w / 2 - x) / TUNE.depth[p.depth];
    s.goY = (window.innerHeight / 2 - p.h / 2 - y) / TUNE.depth[p.depth];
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
     erasing and fading that follow cover the wait.

     First those the window will open on, and the field shows as soon as they
     are here; the others follow while it is already moving, the nearest
     first, and each comes up softly when it lands. */
  let fetching = false;
  let shown = false;

  function away(p) {
    const [x, y] = at(p, s.x, s.y);
    return Math.max(-x - p.w, x - window.innerWidth, -y - p.h, y - window.innerHeight, 0);
  }

  function fetchPlate(p, then) {
    const once = () => { p.el.classList.add("is-here"); then(); };
    p.img.addEventListener("load", once, { once: true });
    p.img.addEventListener("error", once, { once: true });
    if (p.light.dataset.srcset) p.light.srcset = p.light.dataset.srcset;
    p.img.srcset = p.img.dataset.srcset;
    p.img.src = p.img.dataset.src;
  }

  function fetchPlates() {
    if (fetching) return;
    fetching = true;
    const line = plates.slice().sort((a, b) => away(a) - away(b));
    const first = line.filter((p) => away(p) < 60);
    const rest = line.slice(first.length);
    let left = first.length;

    function reveal() {
      if (shown) return;
      shown = true;
      stage.classList.add("is-ready");
      let going = 0;
      (function next() {
        while (going < 3 && rest.length) {
          going++;
          fetchPlate(rest.shift(), () => { going--; next(); });
        }
        if (!going && !rest.length) {
          document.dispatchEvent(new Event("field:ready"));   /* see ahead.js */
        }
      })();
    }

    if (!left) return reveal();
    first.forEach((p) => fetchPlate(p, () => { if (--left <= 0) reveal(); }));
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
