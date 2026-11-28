/* ==========================================================================
   Turntable — plays a folder of registered CAD frames on a canvas.
   Two layers per frame: "l" blueprint line art and "c" the colour render.
     frame   which angle to show (fractional values snap to the nearest frame)
     reveal  0..1, the line art wipes in from the floor up
     mix     0..1, the colour render "materialises" from the floor up
   ========================================================================== */
(function () {
  'use strict';

  function Turntable(canvas, cad, opts) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.opts = opts || {};
    this.frame = 0; this.offset = 0; this.mix = 0; this.reveal = 1;
    this.setCad(cad);
    this.resize();
    if (this.opts.drag) this._bindDrag();
  }

  var P = Turntable.prototype;

  P.setCad = function (cad) {
    this.cad = cad;
    this.imgs = { l: [], c: [] };
    this.started = { l: false, c: false };
  };

  P.load = function (layer) {
    if (!this.cad || this.started[layer]) return;
    this.started[layer] = true;
    var self = this, cad = this.cad, list = this.imgs[layer];
    for (var i = 0; i < cad.n; i++) {
      var img = new Image();
      img.decoding = 'async';
      img.onload = function () { if (self.cad === cad) self.draw(); };
      img.src = cad.dir + '/' + layer + (i < 10 ? '0' : '') + i + '.webp';
      list.push(img);
    }
  };

  /* a full turn wraps round; a half turn swings back the way it came */
  P.index = function (f) {
    var n = this.cad.n, r = Math.round(f);
    if (this.cad.sweep >= 360) return ((r % n) + n) % n;
    var period = 2 * (n - 1), x = ((r % period) + period) % period;
    return x < n ? x : period - x;
  };

  /* where the frame sequence is, as a pair of neighbouring frames and how far
     the picture has dissolved from the first to the second */
  P.blend = function () {
    var cad = this.cad, n = cad.n, f = this.frame + this.offset, base, t, i0, i1;
    if (cad.sweep >= 360) {
      base = Math.floor(f); t = f - base;
      i0 = ((base % n) + n) % n; i1 = (i0 + 1) % n;
    } else {
      var period = 2 * (n - 1), x = ((f % period) + period) % period;
      var pos = x <= n - 1 ? x : period - x;
      base = Math.floor(pos); t = pos - base;
      i0 = base; i1 = Math.min(base + 1, n - 1);
    }
    // hold each view, then dissolve into the next over the last part of the step
    var a = this.opts.blend ? Math.max(0, Math.min(1, (t - 0.55) / 0.45)) : (t >= 0.5 ? 1 : 0);
    a = a * a * (3 - 2 * a);
    return { base: base, i0: i0, i1: i1, a: a };
  };

  /* the angle the model is showing. Unwrapped for full turns (it keeps counting
     past 360) so anything that follows it never spins back the long way. */
  P.turn = function () {
    var cad = this.cad, b = this.blend();
    if (cad.sweep >= 360) return (b.base + b.a) * 360 / cad.n;
    return (b.base + b.a) / (cad.n - 1) * cad.sweep;
  };

  P.angle = function () { return ((this.turn() % 360) + 360) % 360; };

  P.resize = function () {
    var r = this.canvas.getBoundingClientRect();
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = Math.max(1, Math.round(r.width * dpr)), h = Math.max(1, Math.round(r.height * dpr));
    if (this.canvas.width !== w || this.canvas.height !== h) {
      this.canvas.width = w; this.canvas.height = h;
    }
    this.dpr = dpr;
    this.draw();
  };

  P.set = function (frame, mix, reveal) {
    var i0 = this.cad ? this.index(this.frame + this.offset) : -1;
    var changed = false;
    if (frame != null) { this.frame = frame; }
    // tiny steps are skipped to save redraws, but the end stops must always land
    if (mix != null && mix !== this.mix && (Math.abs(mix - this.mix) > 0.002 || mix === 0 || mix === 1)) { this.mix = mix; changed = true; }
    if (reveal != null && reveal !== this.reveal && (Math.abs(reveal - this.reveal) > 0.002 || reveal === 0 || reveal === 1)) { this.reveal = reveal; changed = true; }
    if (changed || this.opts.blend || (this.cad && this.index(this.frame + this.offset) !== i0)) this.draw();
  };

  function ready(img) { return img && img.complete && img.naturalWidth > 0; }

  P._scan = function (y, W, strength) {
    var ctx = this.ctx, g = ctx.createLinearGradient(0, y - 26 * this.dpr, 0, y + 3 * this.dpr);
    g.addColorStop(0, 'rgba(102,126,234,0)');
    g.addColorStop(0.85, 'rgba(129,140,248,' + 0.28 * strength + ')');
    g.addColorStop(1, 'rgba(214,220,255,' + 0.95 * strength + ')');
    ctx.fillStyle = g;
    ctx.fillRect(0, y - 26 * this.dpr, W, 29 * this.dpr);
  };

  P.draw = function () {
    var ctx = this.ctx, cad = this.cad, W = this.canvas.width, H = this.canvas.height;
    ctx.clearRect(0, 0, W, H);
    if (!cad) return;
    var pad = this.opts.pad == null ? 0.04 : this.opts.pad;
    var s = Math.min(W * (1 - 2 * pad) / cad.w, H * (1 - 2 * pad) / cad.h);
    var w = cad.w * s, h = cad.h * s, x = (W - w) / 2, y = (H - h) / 2;
    this.box = { x: x / this.dpr, y: y / this.dpr, w: w / this.dpr, h: h / this.dpr,
                 W: W / this.dpr, H: H / this.dpr };
    var b = this.opts.blend ? this.blend() : { i0: this.index(this.frame + this.offset), i1: 0, a: 0 };
    var revealY = y + h * (1 - this.reveal);
    var fillY = Math.max(y + h * (1 - this.mix), revealY);
    var imgs = this.imgs;

    function layer(kind) {
      var A = imgs[kind][b.i0], B = imgs[kind][b.i1];
      if (b.a < 1 && ready(A)) { ctx.globalAlpha = 1 - b.a; ctx.drawImage(A, x, y, w, h); }
      if (b.a > 0 && ready(B)) { ctx.globalAlpha = b.a; ctx.drawImage(B, x, y, w, h); }
      ctx.globalAlpha = 1;
    }
    if (this.reveal > 0 && fillY > revealY) {
      ctx.save();
      ctx.beginPath(); ctx.rect(0, revealY, W, fillY - revealY); ctx.clip();
      layer('l');
      ctx.restore();
    }
    if (this.mix > 0) {
      ctx.save();
      ctx.beginPath(); ctx.rect(0, fillY, W, H - fillY); ctx.clip();
      layer('c');
      ctx.restore();
    }
    if (this.reveal > 0.004 && this.reveal < 0.996) this._scan(revealY, W, 1);
    if (this.mix > 0.004 && this.mix < 0.996) this._scan(fillY, W, 1);
  };

  P._bindDrag = function () {
    var self = this, c = this.canvas, startX = 0, startOff = 0, down = false;
    this.dragging = function () { return down; };
    c.style.touchAction = 'pan-y';
    c.style.cursor = 'grab';
    c.addEventListener('pointerdown', function (e) {
      down = true; startX = e.clientX; startOff = self.offset;
      c.setPointerCapture(e.pointerId); c.style.cursor = 'grabbing';
      if (self.opts.onGrab) self.opts.onGrab();
    });
    c.addEventListener('pointermove', function (e) {
      if (!down || !self.cad) return;
      var width = c.getBoundingClientRect().width || 1;
      var before = self.index(self.frame + self.offset);
      self.offset = startOff - ((e.clientX - startX) / width) * self.cad.n * 0.9;
      if (self.index(self.frame + self.offset) !== before) self.draw();
      if (self.opts.onSpin) self.opts.onSpin();
    });
    function up() {
      if (!down) return;
      down = false; c.style.cursor = 'grab';
      if (self.opts.onRelease) self.opts.onRelease();
    }
    c.addEventListener('pointerup', up);
    c.addEventListener('pointercancel', up);
  };

  window.Turntable = Turntable;
})();
