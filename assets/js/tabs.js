/* The tabs step aside: off the page on the way down, back at the first move
   up. They used to lie over whatever was scrolled under them, and over a dark
   render or a paragraph neither could be read. The styles are in site.css. */
(function () {
  "use strict";
  var root = document.documentElement, last = window.scrollY;
  root.classList.add("steps-aside");
  function look() {
    var y = Math.max(0, window.scrollY), d = y - last;
    root.classList.toggle("is-down", y > 8);
    if (y < 80) root.classList.remove("tabs-away");
    else if (Math.abs(d) > 5) root.classList.toggle("tabs-away", d > 0);
    if (Math.abs(d) > 5 || y < 80) last = y;
  }
  window.addEventListener("scroll", look, { passive: true });
  look();
})();
