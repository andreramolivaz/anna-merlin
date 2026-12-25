/* The short loops on the project pages.

   Two things the markup cannot say on its own.

   A visitor who has asked their system for less motion should not be
   handed a thing that moves by itself. They get the poster and the
   controls instead, and decide for themselves — the same courtesy the
   field already extends on the home page.

   And a loop that is scrolled past is still being decoded. Off screen it
   is paused, and picked up again on the way back.

   The markup says preload="none" and carries no autoplay, so nothing of a
   film is fetched until it is nearly in view, and not before its poster: the
   still is there first and the film takes over from it, instead of the two
   sharing the line. It starts when its edge comes into the window and no
   earlier, because several of them tell a story from an empty sheet, and
   nobody should arrive in the middle of it. */
(function () {
  var films = document.querySelectorAll("video.film");
  if (!films.length) return;

  var still = window.matchMedia("(prefers-reduced-motion: reduce)");

  function settle() {
    films.forEach(function (v) {
      if (still.matches) {
        v.loop = false;
        v.controls = true;
        v.pause();
      } else {
        v.controls = false;
        v.loop = true;
      }
    });
  }
  settle();
  still.addEventListener ? still.addEventListener("change", settle)
                         : still.addListener(settle);

  function posted(v, then) {
    var first = new Image();
    first.onload = first.onerror = then;
    first.src = v.getAttribute("poster");
  }

  if (!("IntersectionObserver" in window)) {
    if (!still.matches) films.forEach(function (v) { v.play(); });
    return;
  }

  var coming = new IntersectionObserver(function (rows) {
    rows.forEach(function (row) {
      if (!row.isIntersecting || still.matches) return;
      coming.unobserve(row.target);
      row.target.preload = "auto";
    });
  }, { rootMargin: "900px 0px" });

  var watch = new IntersectionObserver(function (rows) {
    rows.forEach(function (row) {
      var v = row.target;
      if (still.matches) return;
      if (row.isIntersecting) {
        var playing = v.play();
        if (playing && playing.catch) playing.catch(function (why) {
          /* a phone saving its battery will not start a film on its own:
             then it gets the controls, and a tap does it */
          if (why.name === "NotAllowedError") v.controls = true;
        });
      } else if (!v.paused) {
        v.pause();
      }
    });
  }, { threshold: 0.08 });

  films.forEach(function (v) {
    posted(v, function () { coming.observe(v); watch.observe(v); });
  });
})();
