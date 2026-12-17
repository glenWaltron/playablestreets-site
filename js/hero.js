// Homepage hero: cross fade between slides, dots jump to a slide.
// A slide holding a <video> stays up until the video ends; photo slides stay 6 seconds.
(function () {
  var slides = document.querySelectorAll('.hero-slide');
  var dots = document.querySelectorAll('.hero-dots button');
  if (!slides.length) return;
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var i = 0, timer;
  function vid(n) { return slides[n].querySelector('video'); }
  function show(n) {
    clearTimeout(timer);
    var old = vid(i); if (old) old.pause();
    slides[i].classList.remove('is-on'); if (dots[i]) dots[i].classList.remove('is-on');
    i = (n + slides.length) % slides.length;
    slides[i].classList.add('is-on'); if (dots[i]) dots[i].classList.add('is-on');
    schedule();
  }
  function schedule() {
    if (still || slides.length < 2) return;
    var v = vid(i);
    if (v) {
      v.currentTime = 0;
      var p = v.play(); if (p && p.catch) p.catch(function () { timer = setTimeout(function () { show(i + 1); }, 6000); });
      v.onended = function () { show(i + 1); };
    } else {
      timer = setTimeout(function () { show(i + 1); }, 6000);
    }
  }
  dots.forEach(function (d, n) { d.addEventListener('click', function () { show(n); }); });
  schedule();
})();
