/* ==========================================================================
   Case-study pages: annotated-photo pins, the CAD turntable, photo zoom.
   The page itself is static HTML written by build/study_page.py.
   ========================================================================== */
(function () {
  'use strict';

  var slug = document.body.getAttribute('data-slug');
  var project = (window.PROJECTS || []).filter(function (p) { return p.slug === slug; })[0];
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------------------------------------------------- annotated photos */
  $$('.st-look').forEach(function (fig) {
    var pins = $$('.pin', fig), rows = $$('.st-legend li', fig);
    function show(k, sticky) {
      pins.forEach(function (p) {
        var on = p.dataset.k === String(k);
        p.classList.toggle('is-on', on);
        if (sticky !== undefined) p.classList.toggle('is-pinned', on && sticky);
      });
      rows.forEach(function (r) { r.classList.toggle('is-on', r.dataset.k === String(k)); });
    }
    function clear() {
      if (pins.some(function (p) { return p.classList.contains('is-pinned'); })) return;
      show(-1);
    }
    pins.forEach(function (p) {
      p.addEventListener('mouseenter', function () { show(p.dataset.k); });
      p.addEventListener('mouseleave', clear);
      p.addEventListener('focus', function () { show(p.dataset.k); });
      p.addEventListener('blur', function () { p.classList.remove('is-pinned'); show(-1); });
      p.addEventListener('click', function (e) {
        e.stopPropagation();
        var was = p.classList.contains('is-pinned');
        show(was ? -1 : p.dataset.k, !was);
      });
    });
    rows.forEach(function (r) {
      r.addEventListener('mouseenter', function () { show(r.dataset.k); });
      r.addEventListener('mouseleave', clear);
      r.addEventListener('click', function () {
        var p = pins[+r.dataset.k];
        show(r.dataset.k, true);
        if (p) p.focus({ preventScroll: true });
      });
    });
    document.addEventListener('click', function (e) {
      if (!fig.contains(e.target)) { pins.forEach(function (p) { p.classList.remove('is-pinned'); }); show(-1); }
    });
  });

  /* authoring aid: open the page with ?pins and click a photo to read the
     x/y percentages to paste into build/studies.py */
  if (/[?&]pins\b/.test(location.search)) {
    document.body.classList.add('pin-author');
    $$('.st-look-media, .st-fig').forEach(function (m) {
      m.addEventListener('click', function (e) {
        var img = m.querySelector('img'), r = img.getBoundingClientRect();
        var x = Math.round((e.clientX - r.left) / r.width * 100);
        var y = Math.round((e.clientY - r.top) / r.height * 100);
        var msg = '(' + x + ', ' + y + ', "label")';
        console.log(img.alt + ': ' + msg);
        var t = document.createElement('span');
        t.className = 'pin-probe'; t.textContent = msg;
        t.style.left = x + '%'; t.style.top = y + '%';
        (m.classList.contains('st-fig') ? img.parentNode : m).appendChild(t);
        setTimeout(function () { t.remove(); }, 4000);
      }, true);
    });
  }

  /* ------------------------------------------------------- photo zoom */
  var zoom = document.createElement('div');
  zoom.className = 'st-zoom'; zoom.hidden = true;
  zoom.setAttribute('role', 'dialog'); zoom.setAttribute('aria-modal', 'true');
  zoom.innerHTML = '<img alt=""><p></p><button type="button" aria-label="Close">×</button>';
  document.body.appendChild(zoom);
  var zImg = zoom.querySelector('img'), zCap = zoom.querySelector('p');
  var lastFocus = null;
  function closeZoom() { zoom.hidden = true; document.documentElement.classList.remove('st-zoomed'); if (lastFocus) lastFocus.focus(); }
  zoom.addEventListener('click', closeZoom);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !zoom.hidden) closeZoom(); });
  $$('.st-fig, .st-hero-media').forEach(function (f) {
    var img = f.querySelector('img');
    f.tabIndex = 0;
    f.setAttribute('role', 'button');
    f.setAttribute('aria-label', 'Enlarge: ' + img.alt);
    function open() {
      if (document.body.classList.contains('pin-author')) return;
      lastFocus = f;
      var srcs = (img.getAttribute('srcset') || '').split(',');
      zImg.src = srcs.length ? srcs[srcs.length - 1].trim().split(' ')[0] : img.src;
      zImg.alt = img.alt;
      var cap = f.querySelector('figcaption');
      zCap.textContent = cap ? cap.textContent : img.alt;
      zoom.hidden = false;
      document.documentElement.classList.add('st-zoomed');
      zoom.querySelector('button').focus();
    }
    f.addEventListener('click', open);
    f.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
  });

  /* ---------------------------------------------------- CAD turntable */
  var canvas = document.getElementById('st-cad');
  if (canvas && project && project.cad && window.Turntable) {
    var read = document.getElementById('st-cad-read');
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var held = false, last = 0, running = false;
    var tt = new window.Turntable(canvas, project.cad, {
      drag: true, blend: true,
      onGrab: function () { held = true; canvas.parentNode.classList.add('was-dragged'); },
      onRelease: function () { held = false; }
    });
    tt.load('c');
    tt.set(0, 1, 1);
    // one full sweep every 18 s, like the hero; the turntable wraps or ping-pongs itself
    var speed = (project.cad.sweep >= 360 ? project.cad.n : project.cad.n - 1) / 18000;
    function tick(now) {
      if (!running) return;
      var dt = last ? Math.min(now - last, 60) : 0; last = now;
      tt.set(held || reduced ? tt.frame : tt.frame + dt * speed, 1, 1);
      if (read) read.textContent = 'θ ' + String(Math.round(tt.angle())).padStart(3, '0') + '°';
      requestAnimationFrame(tick);
    }
    new IntersectionObserver(function (es) {
      var on = es[0].isIntersecting;
      if (on && !running) { running = true; last = 0; tt.resize(); requestAnimationFrame(tick); }
      if (!on) running = false;
    }).observe(canvas);
    window.addEventListener('resize', function () { tt.resize(); });
  }

  /* -------------------------------------- table of contents highlight */
  var links = $$('.st-toc a');
  if (links.length && 'IntersectionObserver' in window) {
    var map = {};
    links.forEach(function (a) { map[a.hash.slice(1)] = a; });
    var spy = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting && map[e.target.id]) {
          links.forEach(function (a) { a.classList.remove('is-on'); });
          map[e.target.id].classList.add('is-on');
        }
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    $$('.st-sec').forEach(function (s) { spy.observe(s); });
  }
})();
