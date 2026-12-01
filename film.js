// Filmy: film pierwszego ekranu po zaladowaniu strony (najpierw plakat), leniwe filmy pod pierwszym ekranem, bez ruchu przy prefers-reduced-motion
(function () {
  var rm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var wszystkie = [].slice.call(document.querySelectorAll('video'));
  if (rm) wszystkie.forEach(function (v) { v.removeAttribute('autoplay'); v.pause(); v.controls = true; });
  function plakat(v) { var p = v.getAttribute('data-lposter'); if (p) { v.poster = p; v.removeAttribute('data-lposter'); } }
  function wczytaj(v) {
    plakat(v);
    [].slice.call(v.querySelectorAll('source[data-src]')).forEach(function (s) { s.src = s.getAttribute('data-src'); s.removeAttribute('data-src'); });
    v.load();
    if (!rm) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  }
  var po = [].slice.call(document.querySelectorAll('video[data-po]'));
  function startPo() { setTimeout(function () { po.forEach(wczytaj); }, 0); }
  if (document.readyState === 'complete') startPo(); else window.addEventListener('load', startPo);
  var leniwe = [].slice.call(document.querySelectorAll('video[data-leniwy]'));
  if ('IntersectionObserver' in window) {
    var iop = new IntersectionObserver(function (wpisy) {
      wpisy.forEach(function (w) { if (w.isIntersecting) { iop.unobserve(w.target); plakat(w.target); } });
    }, { rootMargin: '900px 0px' });
    var io = new IntersectionObserver(function (wpisy) {
      wpisy.forEach(function (w) { if (w.isIntersecting) { io.unobserve(w.target); wczytaj(w.target); } });
    }, { rootMargin: '300px 0px' });
    leniwe.forEach(function (v) { iop.observe(v); io.observe(v); });
  } else leniwe.forEach(wczytaj);
})();
