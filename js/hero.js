// Homepage hero: cross fade between slides every 6 seconds, dots jump to a slide.
(function () {
  var slides = document.querySelectorAll('.hero-slide');
  var dots = document.querySelectorAll('.hero-dots button');
  if (slides.length < 2) return;
  var i = 0, timer;
  function show(n) {
    slides[i].classList.remove('is-on'); dots[i].classList.remove('is-on');
    i = (n + slides.length) % slides.length;
    slides[i].classList.add('is-on'); dots[i].classList.add('is-on');
  }
  function start() { timer = setInterval(function () { show(i + 1); }, 6000); }
  dots.forEach(function (d, n) { d.addEventListener('click', function () { clearInterval(timer); show(n); start(); }); });
  if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) start();
})();
