/* Pictures that are there before the thumb is.

   What is on screen comes first and nothing competes with it. Once that has
   landed, this asks for the rest of the page in order, two at a time,
   instead of leaving each picture to be asked for when it is scrolled to:
   on a phone the browser only starts when a plate is nearly in view, which
   is where the empty rectangles came from.

   On the index it then looks one step further and fetches each project's
   page and its first picture, so that opening one shows it at once. The home
   page does the same for the index — but only when the signature has
   finished and the field is up, because nothing at all is asked for while
   it writes.

   Someone who has asked their browser to save data is left alone. */
(function () {
  "use strict";

  var line = navigator.connection || {};
  if (line.saveData || /2g/.test(line.effectiveType || "")) return;

  var kept = [];                       /* so nothing is dropped half way */

  /* jobs in order, `wide` of them at a time, then `done` */
  function queue(jobs, wide, done) {
    var going = 0, over = false;
    function next() {
      while (going < wide && jobs.length) {
        going++;
        jobs.shift()(finished);
      }
      if (!going && !jobs.length && !over) {
        over = true;
        if (done) done();
      }
    }
    function finished() { going--; setTimeout(next, 0); }
    next();
  }

  function landed(img, then) {
    if (img.complete && img.naturalWidth) { then(); return; }
    function once() {
      img.removeEventListener("load", once);
      img.removeEventListener("error", once);
      then();
    }
    img.addEventListener("load", once);
    img.addEventListener("error", once);
  }

  /* the rest of this page */
  function rest() {
    return Array.prototype.map.call(
      document.querySelectorAll('main img[loading="lazy"]'),
      function (img) {
        return function (then) { landed(img, then); img.loading = "eager"; };
      });
  }

  /* One picture of another page, in the file this screen would choose there.
     Asked for as a bare image: a <picture> copied over whole makes Safari
     fetch the fallback as well. That the browser reads AVIF it has already
     shown, on the page it is on. */
  function fetched(el) {
    return function (then) {
      var copy = new Image();
      var avif = Array.prototype.some.call(document.images, function (i) {
        return /\.avif$/.test(i.currentSrc);
      });
      var from = el.querySelector(avif ? "source" : "img");
      kept.push(copy);
      copy.fetchPriority = "low";
      landed(copy, then);
      if (el.hasAttribute("poster")) copy.src = el.getAttribute("poster");
      else if (!from.hasAttribute("srcset")) copy.src = from.getAttribute("src");
      else {
        copy.sizes = from.getAttribute("sizes");
        copy.srcset = from.getAttribute("srcset");
      }
    };
  }

  /* the start of another page: its html, and the first pictures in it */
  function ahead(url, many) {
    return function (then) {
      fetch(url).then(function (r) { return r.ok ? r.text() : ""; })
        .then(function (html) {
          var page = new DOMParser().parseFromString(html, "text/html");
          var pics = page.querySelectorAll("main picture, main video[poster]");
          queue(Array.prototype.slice.call(pics, 0, many).map(fetched), 2, then);
        })
        .catch(function () { then(); });
    };
  }

  function quietly(fn) {
    if (window.requestIdleCallback) requestIdleCallback(fn, { timeout: 1500 });
    else setTimeout(fn, 250);
  }

  /* the home page */
  if (document.getElementById("stage")) {
    document.addEventListener("field:ready", function () {
      setTimeout(function () {
        quietly(function () { queue([ahead("works.html", 7)], 1); });
      }, 900);                         /* the field is still fading in */
    }, { once: true });
    return;
  }

  /* everywhere else */
  function start() {
    queue(rest(), 2, function () {
      var cards = document.querySelectorAll("a.work-card");
      quietly(function () {
        queue(Array.prototype.map.call(cards, function (a) {
          return ahead(a.getAttribute("href"), 1);
        }), 1);
      });
    });
  }
  if (document.readyState === "complete") start();
  else window.addEventListener("load", start, { once: true });
})();
