/* The square that opens into the project.

   Going from one page to another, the browser follows a picture that carries
   the same name on both and moves it from its old place to its new one. On a
   project page that is the first picture, and works.css names it. Here the
   other end is named: on the index, the cover that was tapped, or on the way
   back the one of the project we came from. Only one at a time may have it.
   Works and explorations go by the same rule.

   A browser that does not know the idea ignores all of it. */
(function () {
  "use strict";
  var NAME = "opening", carrying = null;
  function carry(img) {
    if (carrying) carrying.style.viewTransitionName = "none";
    carrying = img;
    if (img) img.style.viewTransitionName = NAME;
  }
  var keep = { get: function () { try { return sessionStorage.getItem("came-from"); } catch (e) { return null; } },
               set: function (v) { try { sessionStorage.setItem("came-from", v); } catch (e) {} } };
  var here = location.pathname.split("/").pop();
  if (/^(work|exploration)-/.test(here)) keep.set(here);
  else {
    var from = keep.get(), card = from && document.querySelector('a.work-card[href="' + from + '"]');
    if (card) carry(card.querySelector("img"));
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a.work-card");
    if (!a) return;
    var opened = document.querySelector(".opens li:first-child img, .opens .film");
    if (opened) opened.style.viewTransitionName = "none";
    carry(a.querySelector("img"));
  });
})();
