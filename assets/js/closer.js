/* A drawing, close up.

   A plan drawn for a sheet a metre wide is 358 pixels wide on a phone. Tap
   it and it opens at a size that can be read, with the point that was tapped
   still under the finger; move it about; tap again, or press Escape, and it
   goes back to its place on the page. The keyboard can do all of it too. */
(function () {
  "use strict";
  /* a drawing that moves (film.js) opens the drawing it was made from */
  var plates = document.querySelectorAll(".project-plates picture > img, .project-plates video[data-near]");
  if (!plates.length) return;
  var still = window.matchMedia("(prefers-reduced-motion: reduce)");
  var EASE = "cubic-bezier(.22,1,.36,1)";

  var box = document.createElement("div");
  box.className = "closer";
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.setAttribute("aria-label", "Close up");
  box.innerHTML = '<div class="closer-field"><div class="closer-lay"><img alt=""></div></div>' +
                  '<button class="closer-shut" type="button" aria-label="Close">&times;</button>';
  document.body.appendChild(box);
  var field = box.querySelector(".closer-field"), big = box.querySelector("img"),
      shut = box.querySelector(".closer-shut"), from = null;

  /* big enough to read: it fills the height of the screen, and is never less
     than about twice what it was on the page */
  function width(img) {
    var r = img.getAttribute("width") / img.getAttribute("height"), w = img.getBoundingClientRect().width;
    return Math.round(Math.max(innerHeight * .8 * r, w * (innerWidth < 760 ? 2.1 : 1.7)));
  }
  function shown(img) { return img.poster || img.currentSrc; }
  /* The file that has a pixel for every pixel of the screen at this width, and
     none larger: a phone does not need what a laptop does. `data-near` is a
     copy only this asks for, larger than any of those the page chooses from. */
  function sharpest(img, w) {
    if (img.poster) return Array.prototype.some.call(document.images, function (i) {
      return /\.avif/.test(i.currentSrc);
    }) ? img.dataset.near : img.dataset.nearOld;
    var s = img.previousElementSibling, light = /\.avif/.test(img.currentSrc);
    var list = ((s && light ? s.srcset : img.srcset) || "").split(",").map(function (one) {
      var p = one.trim().split(" ");
      return { src: p[0], w: parseInt(p[1], 10) || 0 };
    });
    if (light && img.dataset.near) list.push({ src: img.dataset.near, w: 1e5 });
    var want = w * (window.devicePixelRatio || 1) * .96;
    var fit = list.filter(function (o) { return o.w >= want; })[0] || list[list.length - 1];
    return (fit && fit.src) || img.currentSrc;
  }
  function open(img, x, y) {
    var r = img.getBoundingClientRect(), w = width(img);
    from = img;
    big.src = shown(img);                    /* here already: it opens at once */
    big.alt = img.alt || img.getAttribute("aria-label") || "";
    big.style.width = w + "px";
    big.style.height = Math.round(w * r.height / r.width) + "px";
    var sharp = new Image();
    sharp.onload = function () { if (from === img) big.src = sharp.src; };
    sharp.src = sharpest(img, w);
    box.classList.add("is-open");
    document.documentElement.style.overflow = "hidden";
    /* the point under the finger stays under the finger */
    var fx = (x - r.left) / r.width, fy = (y - r.top) / r.height;
    field.scrollLeft = big.offsetLeft + fx * w - x;
    field.scrollTop = big.offsetTop + fy * big.offsetHeight - y;
    var b = big.getBoundingClientRect();
    if (big.animate && !still.matches) big.animate(
      [{ transform: "translate(" + (r.left - b.left) + "px," + (r.top - b.top) + "px) scale(" + r.width / b.width + ")" },
       { transform: "none" }], { duration: 420, easing: EASE });
    shut.focus({ preventScroll: true });
  }
  function close() {
    if (!from) return;
    var img = from, r = img.getBoundingClientRect(), b = big.getBoundingClientRect();
    from = null;
    box.classList.remove("is-open");
    document.documentElement.style.overflow = "";
    img.focus({ preventScroll: true });
    if (big.animate && !still.matches) big.animate(
      [{ transform: "none" },
       { transform: "translate(" + (r.left - b.left) + "px," + (r.top - b.top) + "px) scale(" + r.width / b.width + ")" }],
      { duration: 320, easing: EASE });
  }
  plates.forEach(function (img) {
    img.tabIndex = 0;
    img.setAttribute("role", "button");
    img.addEventListener("click", function (e) { open(img, e.clientX, e.clientY); });
    img.addEventListener("keydown", function (e) {
      if (e.key !== "Enter" && e.key !== " ") return;
      e.preventDefault();
      open(img, innerWidth / 2, innerHeight / 2);
    });
  });
  shut.addEventListener("click", close);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });

  /* a finger scrolls it by itself; the mouse needs a hand */
  var held = null;
  field.addEventListener("pointerdown", function (e) {
    held = { x: e.clientX, y: e.clientY, l: field.scrollLeft, t: field.scrollTop, far: 0, mouse: e.pointerType === "mouse" };
    if (held.mouse) { field.setPointerCapture(e.pointerId); field.classList.add("is-held"); }
  });
  field.addEventListener("pointermove", function (e) {
    if (!held) return;
    held.far = Math.max(held.far, Math.abs(e.clientX - held.x) + Math.abs(e.clientY - held.y));
    if (held.mouse) { field.scrollLeft = held.l - (e.clientX - held.x); field.scrollTop = held.t - (e.clientY - held.y); }
  });
  field.addEventListener("pointercancel", function () { held = null; field.classList.remove("is-held"); });
  field.addEventListener("pointerup", function () {
    var tap = held && held.far < 6;
    held = null; field.classList.remove("is-held");
    if (tap) close();
  });
})();
