/* The short loops on the project pages.

   Two things the markup cannot say on its own.

   A visitor who has asked their system for less motion should not be
   handed a thing that moves by itself. They get the poster and the
   controls instead, and decide for themselves — the same courtesy the
   field already extends on the home page.

   And a loop that is scrolled past is still being decoded. Off screen it
   is paused, and picked up again on the way back. */
(function () {
  var films = document.querySelectorAll("video.film");
  if (!films.length) return;

  var still = window.matchMedia("(prefers-reduced-motion: reduce)");

  function settle() {
    films.forEach(function (v) {
      if (still.matches) {
        v.autoplay = false;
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

  if (!("IntersectionObserver" in window)) return;

  var watch = new IntersectionObserver(function (rows) {
    rows.forEach(function (row) {
      var v = row.target;
      if (still.matches) return;
      if (row.isIntersecting) {
        var playing = v.play();
        if (playing && playing.catch) playing.catch(function () {});
      } else if (!v.paused) {
        v.pause();
      }
    });
  }, { rootMargin: "120px 0px" });

  films.forEach(function (v) { watch.observe(v); });
})();
