/* ==========================================================================
   Portfolio behaviour: grid, filters, and the project gallery.
   Project data comes from data/projects.js, which build/build.py generates.
   ========================================================================== */
(function () {
  'use strict';

  var PROJECTS   = window.PROJECTS || [];
  var CATEGORIES = window.CATEGORIES || [];
  var $  = function (s, r) { return (r || document).querySelector(s); };

  var grid     = $('#grid');
  var filters  = $('#filters');
  var emptyMsg = $('#empty');

  /* ------------------------------------------------------------ utilities */

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function counts(project) {
    var photos = 0, videos = 0;
    project.slots.forEach(function (slot) {
      slot.items.forEach(function (item) {
        if (item.kind === 'video') videos++; else photos++;
      });
    });
    return { photos: photos, videos: videos };
  }

  function playIcon(size) {
    var s = size || 22;
    return '<svg width="' + s + '" height="' + s + '" viewBox="0 0 24 24" aria-hidden="true">' +
           '<circle cx="12" cy="12" r="11" fill="rgba(255,255,255,.92)"/>' +
           '<path d="M9.7 8.2l6.1 3.8-6.1 3.8z" fill="#0a0e27"/></svg>';
  }

  /* ---------------------------------------------------------------- stats */

  (function heroStats() {
    var host = $('#hero-stats');
    if (!host) return;
    var photos = 0, videos = 0;
    PROJECTS.forEach(function (p) {
      var c = counts(p); photos += c.photos; videos += c.videos;
    });
    var cats = {};
    PROJECTS.forEach(function (p) { cats[p.cat] = 1; });
    [[PROJECTS.length, 'Projects'],
     [photos + videos, 'Photos & videos'],
     [Object.keys(cats).length, 'Disciplines'],
     ['2', 'FRC teams']
    ].forEach(function (pair) {
      var wrap = el('div');
      wrap.appendChild(el('dt', null, String(pair[0])));
      wrap.appendChild(el('dd', null, pair[1]));
      host.appendChild(wrap);
    });
  })();

  $('#year').textContent = new Date().getFullYear();

  /* ----------------------------------------------------------------- grid */

  function studyUrl(project) { return 'projects/' + project.slug + '/'; }

  function buildCard(project) {
    // a project with a written case study links to its page; the rest open the gallery
    var card = el(project.study ? 'a' : 'button', 'card' + (project.study ? ' has-study' : ''));
    if (project.study) card.href = studyUrl(project); else card.type = 'button';
    card.id = project.slug;
    card.dataset.cat = project.cat;
    card.setAttribute('aria-label', project.study
      ? 'Read the ' + project.title + ' case study'
      : 'Open the ' + project.title + ' gallery');

    var media = el('div', 'card-media' + (project.card.length > 1 ? ' is-split' : ''));
    project.card.forEach(function (src) {
      var img = el('img');
      img.src = src;
      img.alt = project.title;
      img.loading = 'lazy';
      img.decoding = 'async';
      media.appendChild(img);
    });

    var c = counts(project);
    var badges = el('div', 'card-badges');
    if (project.status) {
      badges.appendChild(el('span', 'badge badge-live', project.status));
    }
    badges.appendChild(el('span', 'badge', c.photos + (c.photos === 1 ? ' photo' : ' photos')));
    if (c.videos) {
      var v = el('span', 'badge');
      v.innerHTML = playIcon(11) + '<span>' + c.videos + (c.videos === 1 ? ' video' : ' videos') + '</span>';
      badges.appendChild(v);
    }
    if (project.cad) badges.appendChild(el('span', 'badge badge-cad', '360° CAD'));
    if (project.study) badges.appendChild(el('span', 'badge badge-study', 'Case study'));
    media.appendChild(badges);
    media.appendChild(el('span', 'card-open', project.study ? 'Read the case study →' : 'View gallery →'));
    card.appendChild(media);

    var body  = el('div', 'card-body');
    var title = el('div', 'card-title');
    title.appendChild(el('h3', null, project.title));
    if (project.subtitle) title.appendChild(el('span', 'card-sub', project.subtitle));
    body.appendChild(title);
    body.appendChild(el('p', 'card-tagline', project.tagline));

    if (project.tags && project.tags.length) {
      var tags = el('div', 'card-tags');
      project.tags.slice(0, 4).forEach(function (t) { tags.appendChild(el('span', 'tag', t)); });
      body.appendChild(tags);
    }
    card.appendChild(body);

    if (!project.study) card.addEventListener('click', function () { openGallery(project.slug); });
    return card;
  }

  if (grid) PROJECTS.forEach(function (p) { grid.appendChild(buildCard(p)); });

  /* -------------------------------------------------------------- filters */

  var activeCat = 'all';

  if (filters) CATEGORIES.forEach(function (cat) {
    var n = cat.id === 'all'
      ? PROJECTS.length
      : PROJECTS.filter(function (p) { return p.cat === cat.id; }).length;
    if (!n) return;

    var chip = el('button', 'chip');
    chip.type = 'button';
    chip.setAttribute('role', 'tab');
    chip.setAttribute('aria-selected', String(cat.id === 'all'));
    chip.dataset.cat = cat.id;
    chip.innerHTML = cat.label + '<small>' + n + '</small>';
    chip.addEventListener('click', function () { applyFilter(cat.id); });
    filters.appendChild(chip);
  });

  function applyFilter(catId) {
    activeCat = catId;
    var shown = 0;
    Array.prototype.forEach.call(grid.children, function (card) {
      var on = catId === 'all' || card.dataset.cat === catId;
      card.hidden = !on;
      if (on) shown++;
    });
    Array.prototype.forEach.call(filters.children, function (chip) {
      chip.setAttribute('aria-selected', String(chip.dataset.cat === catId));
    });
    emptyMsg.hidden = shown > 0;
  }

  /* ----------------------------------------------------- header index menu */

  function groupedProjects() {
    return CATEGORIES.filter(function (c) { return c.id !== 'all'; })
      .map(function (c) {
        return { label: c.label, items: PROJECTS.filter(function (p) { return p.cat === c.id; }) };
      })
      .filter(function (g) { return g.items.length; });
  }

  function fillIndex(host, flat) {
    groupedProjects().forEach(function (group) {
      var wrap = el(flat ? 'div' : 'div', flat ? null : 'index-group');
      wrap.appendChild(el('h4', null, group.label));
      var list = flat ? wrap : el('div', 'index-group-items');
      group.items.forEach(function (p) {
        var a = el('a', null, p.title);
        if (p.study) {
          a.href = studyUrl(p);
          a.appendChild(el('em', 'index-study', 'case study'));
          a.addEventListener('click', closeMenus);
        } else {
          a.href = '#' + p.slug;
          a.addEventListener('click', function (e) {
            e.preventDefault();
            closeMenus();
            openGallery(p.slug);
          });
        }
        list.appendChild(a);
      });
      if (!flat) wrap.appendChild(list);
      host.appendChild(wrap);
    });
  }

  var indexBtn   = $('#index-btn');
  var indexPanel = $('#index-panel');
  fillIndex(indexPanel, false);

  var menuToggle = $('#menu-toggle');
  var mobileNav  = $('#site-nav-mobile');
  [['Featured', '#featured'], ['Projects', '#work'], ['About', '#about'], ['GitHub', 'https://github.com/27sinag']].forEach(function (item) {
    var a = el('a', null, item[0]);
    a.href = item[1];
    if (item[1].charAt(0) !== '#') { a.target = '_blank'; a.rel = 'noopener'; }
    a.addEventListener('click', closeMenus);
    mobileNav.appendChild(a);
  });
  fillIndex(mobileNav, true);

  function closeMenus() {
    indexPanel.hidden = true;
    indexBtn.setAttribute('aria-expanded', 'false');
    mobileNav.hidden = true;
    menuToggle.setAttribute('aria-expanded', 'false');
  }
  closeMenus();

  indexBtn.addEventListener('click', function (e) {
    e.stopPropagation();
    var open = indexPanel.hidden;
    closeMenus();
    indexPanel.hidden = !open;
    indexBtn.setAttribute('aria-expanded', String(open));
  });

  menuToggle.addEventListener('click', function (e) {
    e.stopPropagation();
    var open = mobileNav.hidden;
    closeMenus();
    mobileNav.hidden = !open;
    menuToggle.setAttribute('aria-expanded', String(open));
  });

  document.addEventListener('click', function (e) {
    if (!indexPanel.hidden && !indexPanel.contains(e.target) && e.target !== indexBtn) closeMenus();
  });

  /* -------------------------------------------------------------- gallery */

  var lb        = $('#lightbox');
  var lbStage   = $('#lb-stage');
  var lbStrip   = $('#lb-strip');
  var lbTitle   = $('#lb-title');
  var lbSub     = $('#lb-sub');
  var lbDesc    = $('#lb-desc');
  var lbCurrent = $('#lb-current');
  var lbTotal   = $('#lb-total');
  var lbPrev    = $('#lb-prev');
  var lbNext    = $('#lb-next');

  var current = null;   // active project
  var slots   = [];     // its gallery slots, plus a 360° CAD slot when it has one
  var slot    = 0;      // active slot index
  var spin    = null;   // live turntable while the CAD slot is showing
  var lastFocus = null;

  function openGallery(slug, startAt, fromHistory) {
    var project = PROJECTS.filter(function (p) { return p.slug === slug; })[0];
    if (!project || !project.slots.length) return;

    current   = project;
    slots     = project.slots.concat(project.cad && window.Turntable ? [{ spin: true }] : []);
    if (startAt === 'cad') startAt = slots.length - 1;
    slot      = Math.min(Math.max(startAt || 0, 0), slots.length - 1);
    lastFocus = document.activeElement;

    lbTitle.textContent = project.title;
    lbSub.textContent   = [project.subtitle, project.status].filter(Boolean).join(' · ');
    fillDesc(project);
    lbTotal.textContent = slots.length;

    buildStrip();
    lb.hidden = false;
    lockScroll(true);
    render();
    $('#lb-close').focus();

    // push a history entry so Back / the phone's back gesture closes the gallery
    // rather than leaving the site
    if (!fromHistory && history.pushState) {
      history.pushState({ gallery: slug }, '', location.pathname + location.search + '#' + slug);
    }
  }

  function fillDesc(project) {
    lbDesc.textContent = '';
    lbDesc.appendChild(el('span', null, project.body));
    if (project.notes && project.notes.length) {
      var dl = el('dl', 'lb-notes');
      project.notes.forEach(function (n) {
        var d = el('div');
        d.appendChild(el('dt', null, n[0]));
        d.appendChild(el('dd', null, n[1]));
        dl.appendChild(d);
      });
      lbDesc.appendChild(dl);
    }
    if (project.study && !document.body.classList.contains('is-study')) {
      var a = el('a', 'lb-study', 'Read the full case study →');
      a.href = studyUrl(project);
      lbDesc.appendChild(a);
    }
  }

  // any element with data-gallery="<slug>" opens that gallery
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('[data-gallery]');
    if (t) { e.preventDefault(); openGallery(t.getAttribute('data-gallery')); }
  });

  function closeGallery(fromHistory) {
    stopVideos();
    stopSpin();
    lb.hidden = true;
    lockScroll(false);
    current = null;
    if (!fromHistory && history.state && history.state.gallery) {
      history.back();
    } else if (!fromHistory && history.replaceState) {
      history.replaceState(null, '', location.pathname + location.search);
    }
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  var scrollY = 0;
  function lockScroll(on) {
    if (on) {
      scrollY = window.scrollY;
      document.body.style.cssText =
        'position:fixed;top:' + -scrollY + 'px;left:0;right:0;overflow:hidden';
    } else {
      document.body.style.cssText = '';
      window.scrollTo(0, scrollY);
    }
  }

  function stopSpin() {
    if (spin) { cancelAnimationFrame(spin.raf); window.removeEventListener('resize', spin.onResize); spin = null; }
  }

  /* interactive CAD viewer: drag to rotate, button flips blueprint / render */
  function spinNode() {
    var cad = current.cad;
    var wrap = el('div', 'lb-spin');
    wrap.style.aspectRatio = cad.w + ' / ' + cad.h;
    var canvas = document.createElement('canvas');
    wrap.appendChild(canvas);
    var hint = el('span', 'lb-spin-hint', 'Drag to rotate');
    var toggle = el('button', 'lb-spin-toggle', 'Blueprint view');
    toggle.type = 'button';
    wrap.appendChild(hint); wrap.appendChild(toggle);

    var state = { raf: 0, target: 1, grabbed: false };
    requestAnimationFrame(function () {
      var tt = new window.Turntable(canvas, cad, {
        drag: true, pad: 0.02,
        onGrab: function () { state.grabbed = true; hint.classList.add('is-gone'); }
      });
      tt.load('c'); tt.load('l');
      tt.set(0, 0, 1);
      var last = performance.now();
      (function loop(now) {
        state.raf = requestAnimationFrame(loop);
        var dt = Math.min(now - last, 60); last = now;
        if (!state.grabbed) tt.frame += dt * 0.0045;
        var m = tt.mix + (state.target - tt.mix) * 0.09;
        tt.set(tt.frame, Math.abs(state.target - m) < 0.02 ? state.target : m, 1);
      })(last);
      state.onResize = function () { tt.resize(); };
      window.addEventListener('resize', state.onResize);
      toggle.addEventListener('click', function () {
        state.target = state.target ? 0 : 1;
        toggle.textContent = state.target ? 'Blueprint view' : 'Rendered view';
      });
    });
    spin = state;
    return wrap;
  }

  function stopVideos() {
    Array.prototype.forEach.call(lbStage.querySelectorAll('video'), function (v) {
      v.pause();
      v.removeAttribute('src');
      v.load();
    });
  }

  function mediaNode(item, alt) {
    if (item.kind === 'video') {
      var v = document.createElement('video');
      v.src = item.src;
      v.poster = item.poster;
      v.controls = true;
      v.playsInline = true;
      v.preload = 'metadata';
      v.setAttribute('aria-label', alt);
      if (item.w && item.h) v.style.aspectRatio = item.w + ' / ' + item.h;
      return v;
    }
    var img = el('img');
    img.src = item.src;
    img.alt = alt;
    img.decoding = 'async';
    if (item.w && item.h) img.style.aspectRatio = item.w + ' / ' + item.h;
    return img;
  }

  function render() {
    stopVideos();
    stopSpin();
    lbStage.innerHTML = '';

    var s = slots[slot];
    lbStage.className = 'lb-stage' + (s.split ? ' is-split' : '');
    if (s.spin) {
      lbStage.appendChild(spinNode());
    } else {
      s.items.forEach(function (item, i) {
        lbStage.appendChild(mediaNode(item, current.title + ' — item ' + (slot + 1) +
          (s.split ? String.fromCharCode(97 + i) : '')));
      });
    }

    lbCurrent.textContent = slot + 1;
    lbPrev.disabled = slot === 0;
    lbNext.disabled = slot === slots.length - 1;

    Array.prototype.forEach.call(lbStrip.children, function (t, i) {
      t.setAttribute('aria-selected', String(i === slot));
    });
    var active = lbStrip.children[slot];
    if (active && active.scrollIntoView) {
      active.scrollIntoView({ block: 'nearest', inline: 'center',
        behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
    }
  }

  function prefersReducedMotion() {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function buildStrip() {
    lbStrip.innerHTML = '';
    slots.forEach(function (s, i) {
      var t = el('button', 'thumb' + (s.split ? ' is-split' : '') + (s.spin ? ' is-spin' : ''));
      t.type = 'button';
      t.setAttribute('role', 'tab');
      t.setAttribute('aria-label', s.spin ? 'Interactive 360° CAD model' : 'Go to item ' + (i + 1));
      if (s.spin) {
        var cadImg = el('img');
        cadImg.src = current.cad.dir + '/l00.webp';
        cadImg.alt = '';
        t.appendChild(cadImg);
        t.appendChild(el('span', 'thumb-360', '360°'));
        t.addEventListener('click', function () { slot = i; render(); });
        lbStrip.appendChild(t);
        return;
      }
      s.items.forEach(function (item) {
        var img = el('img');
        img.src = item.strip;
        img.alt = '';
        img.loading = 'lazy';
        t.appendChild(img);
      });
      if (s.items && s.items.some(function (item) { return item.kind === 'video'; })) {
        var badge = el('span', 'thumb-play');
        badge.innerHTML = playIcon(20);
        t.appendChild(badge);
      }
      t.addEventListener('click', function () { slot = i; render(); });
      lbStrip.appendChild(t);
    });
  }

  function step(delta) {
    if (!current) return;
    var next = slot + delta;
    if (next < 0 || next >= slots.length) return;
    slot = next;
    render();
  }

  lbPrev.addEventListener('click', function () { step(-1); });
  lbNext.addEventListener('click', function () { step(1); });
  $('#lb-close').addEventListener('click', closeGallery);

  // clicking the empty space around the media closes; clicking the media does not
  lb.addEventListener('click', function (e) {
    if (e.target === lb || e.target === lbStage) closeGallery();
  });
  $('.lb-body').addEventListener('click', function (e) {
    if (e.target === e.currentTarget) closeGallery();
  });

  document.addEventListener('keydown', function (e) {
    if (lb.hidden) {
      if (e.key === 'Escape') closeMenus();
      return;
    }
    if (e.key === 'Escape')      { closeGallery(); }
    else if (e.key === 'ArrowLeft')  { step(-1); }
    else if (e.key === 'ArrowRight') { step(1); }
    else if (e.key === 'Home')   { slot = 0; render(); }
    else if (e.key === 'End')    { slot = slots.length - 1; render(); }
    else if (e.key === 'Tab')    { trapFocus(e); }
  });

  function trapFocus(e) {
    var focusable = lb.querySelectorAll('button:not(:disabled), video, [href]');
    if (!focusable.length) return;
    var first = focusable[0], last = focusable[focusable.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }

  /* swipe, but not while the pointer is on a video's controls */
  var tx = 0, ty = 0, swiping = false;
  lb.addEventListener('touchstart', function (e) {
    if (e.touches.length !== 1 || e.target.tagName === 'VIDEO' || e.target.tagName === 'CANVAS') { swiping = false; return; }
    tx = e.touches[0].clientX; ty = e.touches[0].clientY; swiping = true;
  }, { passive: true });

  lb.addEventListener('touchend', function (e) {
    if (!swiping) return;
    swiping = false;
    var dx = e.changedTouches[0].clientX - tx;
    var dy = e.changedTouches[0].clientY - ty;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.6) step(dx < 0 ? 1 : -1);
  }, { passive: true });

  window.Portfolio = { openGallery: openGallery };

  /* deep link: /#slug opens that project straight away */
  function slugFromHash() {
    var h = decodeURIComponent(location.hash.replace('#', ''));
    return PROJECTS.some(function (p) { return p.slug === h; }) ? h : null;
  }

  var initial = slugFromHash();
  if (initial) {
    if (history.replaceState) history.replaceState({ gallery: initial }, '', '#' + initial);
    openGallery(initial, 0, true);
  }

  window.addEventListener('popstate', function (e) {
    var slug = (e.state && e.state.gallery) || slugFromHash();
    if (slug) {
      if (!current || current.slug !== slug) openGallery(slug, 0, true);
    } else if (!lb.hidden) {
      closeGallery(true);
    }
  });
})();
