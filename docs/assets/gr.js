/* Galen Reader: one script for every page. Reader/Scholarly view (remembered site-wide), Greek beside the English,
   text size, reveal on scroll, reading progress, the book picker. Everything works without it; motion respects reduced-motion. */
(function () {
  var d = document, h = d.documentElement, ls = window.localStorage;
  function get(k) { try { return ls.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { ls.setItem(k, v); } catch (e) {} }

  // views: applied before paint by the inline line in <head>; here we wire the buttons
  function flag(cls, key, on) { h.classList.toggle(cls, on); set(key, on ? '1' : '0'); sync(); }
  function sync() {
    d.querySelectorAll('[data-toggle]').forEach(function (b) {
      b.setAttribute('aria-pressed', h.classList.contains(b.dataset.toggle) ? 'true' : 'false');
    });
  }
  d.addEventListener('click', function (e) {
    var b = e.target.closest('[data-toggle]');
    if (b) {
      var c = b.dataset.toggle, on = !h.classList.contains(c);
      flag(c, 'gr-' + c, on);
      if (c === 'scholarly' && on) {
        d.querySelectorAll('.sch').forEach(function (el) { el.classList.add('anim'); });
        var t = d.querySelector(b.dataset.jump || '');
        if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
      return;
    }
    var o = e.target.closest('[data-show-sch]');
    if (o) {
      var here = d.getElementById('scholarly');
      if (!h.classList.contains('scholarly')) flag('scholarly', 'gr-scholarly', true);
      if (here) { e.preventDefault(); here.querySelectorAll('.sch').forEach(function (el) { el.classList.add('anim'); }); here.classList.add('anim'); here.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
      return;
    }
    var s = e.target.closest('[data-size]');
    if (s) {
      var steps = ['var(--t-base)', 'var(--t-read)', 'var(--t-lg)', 'var(--t-xl)'];
      var i = +(get('gr-size') || 1) + (+s.dataset.size);
      i = Math.max(0, Math.min(steps.length - 1, i));
      set('gr-size', i);
      d.querySelectorAll('.text').forEach(function (t) { t.style.setProperty('--fs', steps[i]); });
    }
  });
  sync();
  var si = get('gr-size');
  if (si !== null) d.querySelectorAll('.text').forEach(function (t) {
    t.style.setProperty('--fs', ['var(--t-base)', 'var(--t-read)', 'var(--t-lg)', 'var(--t-xl)'][+si] || 'var(--t-read)');
  });

  // book picker
  d.querySelectorAll('select[data-go]').forEach(function (s) {
    s.addEventListener('change', function () { if (s.value) location.href = s.value; });
  });

  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // masthead rule once the page moves; reading progress; slow parallax on scene bands
  var mast = d.querySelector('.mast'), bar = d.querySelector('.progress'), bands = d.querySelectorAll('.band .bg img'), tick = false;
  function frame() {
    tick = false;
    var y = window.scrollY;
    if (mast) mast.classList.toggle('scrolled', y > 8);
    if (bar) {
      var max = h.scrollHeight - innerHeight;
      bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, y / max) : 0) + ')';
    }
    if (!still) bands.forEach(function (img) {
      var r = img.parentNode.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) return;
      var p = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
      img.style.transform = 'scale(1.12) translateY(' + (p * -6).toFixed(2) + '%)';
    });
  }
  addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(frame); } }, { passive: true });
  frame();

  // reveal on scroll
  var els = d.querySelectorAll('[data-reveal]');
  if (still || !('IntersectionObserver' in window)) { els.forEach(function (el) { el.classList.add('in'); }); }
  else {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    els.forEach(function (el) { io.observe(el); });
  }
})();
