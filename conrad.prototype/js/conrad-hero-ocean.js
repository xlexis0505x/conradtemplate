/**
 * Conrad Prototype — Minimal 1-Bit Pixel Bathymetry, Ocean Swell & Abyssal Floor Canvas
 * Monochrome pixel-art ocean waves, denser current particles with cursor wake,
 * sonar ripples, and a stepped 1-bit abyssal seabed ridge along the bottom edge.
 */
(function () {
  "use strict";

  var GRID_STEP = 14;
  var PARTICLE_COUNT = 165;
  var MAX_RIPPLES = 5;

  var activeState = null;

  function destroyActive() {
    if (!activeState) return;
    activeState.destroyed = true;
    if (activeState.rafId) cancelAnimationFrame(activeState.rafId);
    if (activeState.resizeObserver) activeState.resizeObserver.disconnect();
    if (activeState.intersectionObserver) activeState.intersectionObserver.disconnect();
    window.removeEventListener("resize", activeState.onResize);
    document.removeEventListener("visibilitychange", activeState.onVisibility);
    if (activeState.host) {
      activeState.host.removeEventListener("pointermove", activeState.onPointerMove);
      activeState.host.removeEventListener("pointerleave", activeState.onPointerLeave);
    }
    activeState = null;
  }

  function mount(container, hostSection) {
    if (!container) return;
    var existing = container.querySelector("canvas.conrad-hero-ocean-canvas");
    if (existing && activeState && activeState.canvas === existing && !activeState.destroyed) {
      return;
    }

    destroyActive();

    var canvas = document.createElement("canvas");
    canvas.className = "conrad-hero-ocean-canvas";
    canvas.setAttribute("aria-hidden", "true");
    container.insertBefore(canvas, container.firstChild);

    var ctx = canvas.getContext("2d", { alpha: true });
    if (!ctx) return;

    var state = {
      canvas: canvas,
      host: hostSection || container,
      destroyed: false,
      visible: true,
      rafId: 0,
      width: 0,
      height: 0,
      dpr: 1,
      pointerX: -9999,
      pointerY: -9999,
      pointerVX: 0,
      pointerVY: 0,
      pointerActive: false,
      lastRippleTime: 0,
      ripples: [],
      particles: [],
      resizeObserver: null,
      intersectionObserver: null,
      onResize: null,
      onVisibility: null,
      onPointerMove: null,
      onPointerLeave: null
    };

    function initParticles() {
      state.particles.length = 0;
      var w = state.width || 1200;
      var h = state.height || 711;
      for (var i = 0; i < PARTICLE_COUNT; i++) {
        var isBubble = i % 9 === 0;
        var speed = isBubble ? 0.08 + Math.random() * 0.14 : 0.25 + Math.random() * 0.52;
        state.particles.push({
          x: Math.random() * w,
          y: Math.random() * h,
          baseVx: speed,
          baseVy: isBubble ? -(0.18 + Math.random() * 0.2) : 0,
          vx: speed,
          vy: 0,
          len: isBubble ? 2 : (i % 4 === 0 ? 6 : (i % 2 === 0 ? 4 : 2)),
          isBubble: isBubble,
          alpha: isBubble ? 0.28 + Math.random() * 0.2 : 0.14 + Math.random() * 0.28,
          phase: Math.random() * Math.PI * 2
        });
      }
    }

    function resize() {
      if (state.destroyed) return;
      var rect = container.getBoundingClientRect();
      var w = Math.max(1, Math.floor(rect.width));
      var h = Math.max(1, Math.floor(rect.height));
      var dpr = Math.min(window.devicePixelRatio || 1, 2);

      if (w === state.width && h === state.height && dpr === state.dpr) return;
      state.width = w;
      state.height = h;
      state.dpr = dpr;

      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.imageSmoothingEnabled = false;

      if (state.particles.length === 0) {
        initParticles();
      }
    }

    state.onResize = resize;
    resize();

    state.onPointerMove = function (e) {
      var rect = canvas.getBoundingClientRect();
      var nx = e.clientX - rect.left;
      var ny = e.clientY - rect.top;

      if (state.pointerActive) {
        state.pointerVX = Math.max(-14, Math.min(14, nx - state.pointerX));
        state.pointerVY = Math.max(-14, Math.min(14, ny - state.pointerY));
      }
      state.pointerX = nx;
      state.pointerY = ny;
      state.pointerActive = true;

      var now = performance.now();
      var moved = Math.hypot(state.pointerVX, state.pointerVY);
      if (moved > 3 && now - state.lastRippleTime > 150) {
        state.lastRippleTime = now;
        state.ripples.push({
          x: nx,
          y: ny,
          radius: 4,
          maxRadius: 260,
          alpha: 0.48
        });
        if (state.ripples.length > MAX_RIPPLES) {
          state.ripples.shift();
        }
      }
    };

    state.onPointerLeave = function () {
      state.pointerActive = false;
      state.pointerVX = 0;
      state.pointerVY = 0;
    };

    state.onVisibility = function () {
      if (!document.hidden && state.visible && !state.destroyed && !state.rafId) {
        state.rafId = requestAnimationFrame(tick);
      }
    };

    state.host.addEventListener("pointermove", state.onPointerMove, { passive: true });
    state.host.addEventListener("pointerleave", state.onPointerLeave, { passive: true });
    window.addEventListener("resize", state.onResize, { passive: true });
    document.addEventListener("visibilitychange", state.onVisibility);

    if (typeof ResizeObserver !== "undefined") {
      state.resizeObserver = new ResizeObserver(resize);
      state.resizeObserver.observe(container);
    }

    if (typeof IntersectionObserver !== "undefined") {
      state.intersectionObserver = new IntersectionObserver(function (entries) {
        state.visible = !!(entries[0] && entries[0].isIntersecting);
        if (state.visible && !document.hidden && !state.destroyed && !state.rafId) {
          state.rafId = requestAnimationFrame(tick);
        }
      }, { threshold: 0.01 });
      state.intersectionObserver.observe(container);
    }

    function tick(now) {
      state.rafId = 0;
      if (state.destroyed || document.hidden || !state.visible) return;
      if (!document.body.contains(canvas)) {
        destroyActive();
        return;
      }

      var w = state.width;
      var h = state.height;
      var t = now * 0.001;

      ctx.clearRect(0, 0, w, h);

      // Update expanding pixel sonar ripples
      for (var r = state.ripples.length - 1; r >= 0; r--) {
        var rip = state.ripples[r];
        rip.radius += 2.8;
        rip.alpha *= 0.972;
        if (rip.radius >= rip.maxRadius || rip.alpha < 0.02) {
          state.ripples.splice(r, 1);
        }
      }

      // 1. Dense Pixel Ocean Swell & Bathymetry Matrix (2x2 px monochrome)
      var cols = Math.ceil(w / GRID_STEP);
      var rows = Math.ceil(h / GRID_STEP);
      var offsetX = Math.floor((w - (cols - 1) * GRID_STEP) * 0.5);
      var offsetY = Math.floor((h - (rows - 1) * GRID_STEP) * 0.5);

      for (var gy = 0; gy < rows; gy++) {
        var py = offsetY + gy * GRID_STEP;
        var depthFactor = gy / Math.max(1, rows - 1);

        for (var gx = 0; gx < cols; gx++) {
          var px = offsetX + gx * GRID_STEP;

          // Rolling horizontal ocean swell + diagonal current interference
          var swell =
            Math.sin(gx * 0.16 - t * 0.85 + Math.sin(gy * 0.25) * 0.9) +
            0.55 * Math.sin(gx * 0.09 + gy * 0.28 - t * 0.55);

          // Quantize into crisp 1-bit contour bands
          var band = Math.round((swell + 1.55) * 2.5) / 2.5;
          var dotAlpha = 0.03 + Math.max(0, Math.min(1, band * 0.34)) * (0.09 + depthFactor * 0.07);

          // Highlight wave crests slightly as 4x2 pixel flecks
          var isCrest = swell > 1.05;

          if (state.pointerActive) {
            var dxp = px - state.pointerX;
            var dyp = py - state.pointerY;
            var distSq = dxp * dxp + dyp * dyp;
            if (distSq < 19600) { // 140px radius
              var prox = 1 - Math.sqrt(distSq) / 140;
              dotAlpha += prox * 0.22;
            }
          }

          for (var ri = 0; ri < state.ripples.length; ri++) {
            var rp = state.ripples[ri];
            var dr = Math.abs(Math.hypot(px - rp.x, py - rp.y) - rp.radius);
            if (dr < 24) {
              dotAlpha += (1 - dr / 24) * rp.alpha * 0.65;
            }
          }

          if (dotAlpha > 0.025) {
            ctx.fillStyle = "rgba(255,255,255," + Math.min(0.58, dotAlpha).toFixed(3) + ")";
            ctx.fillRect(px, py, isCrest ? 4 : 2, 2);
          }
        }
      }

      // 2. Denser 1-Bit Abyssal Current Wake & Micro-Bubbles
      for (var i = 0; i < state.particles.length; i++) {
        var p = state.particles[i];

        var targetVx = p.baseVx;
        var targetVy = p.baseVy + Math.sin(t * 0.9 + p.phase) * 0.12;

        if (state.pointerActive) {
          var dx = p.x - state.pointerX;
          var dy = p.y - state.pointerY;
          var d2 = dx * dx + dy * dy;
          if (d2 < 14400 && d2 > 1) { // 120px wake radius
            var d = Math.sqrt(d2);
            var force = (1 - d / 120);
            p.vx += (dx / d) * force * 0.62 + state.pointerVX * force * 0.07;
            p.vy += (dy / d) * force * 0.62 + state.pointerVY * force * 0.07;
          }
        }

        p.vx += (targetVx - p.vx) * 0.05;
        p.vy += (targetVy - p.vy) * 0.06;

        p.x += p.vx;
        p.y += p.vy;

        if (p.x > w + 8) p.x = -8;
        if (p.x < -8) p.x = w + 8;
        if (p.y > h + 8) p.y = -8;
        if (p.y < -8) p.y = h + 8;

        var rx = Math.round(p.x);
        var ry = Math.round(p.y);
        ctx.fillStyle = "rgba(255,255,255," + p.alpha.toFixed(2) + ")";
        ctx.fillRect(rx, ry, p.len, 2);
      }

      // 3. Stepped 1-Bit Pixel Seabed Ridge along the bottom edge
      var stepW = 6;
      var ridgeCols = Math.ceil(w / stepW);
      ctx.fillStyle = "rgba(255,255,255,0.12)";
      for (var sx = 0; sx < ridgeCols; sx++) {
        var ridgeH =
          6 +
          Math.floor(
            (Math.sin(sx * 0.14) * 0.5 + 0.5) * 14 +
            (Math.cos(sx * 0.37) * 0.5 + 0.5) * 8
          );
        var ryTop = h - ridgeH;
        ctx.fillRect(sx * stepW, ryTop, stepW - 2, 2);
        if (sx % 7 === 0 && ridgeH > 12) {
          // Tiny 1-bit seabed nodule/sediment pixel
          ctx.fillRect(sx * stepW + 2, ryTop - 4, 2, 2);
        }
      }

      state.pointerVX *= 0.82;
      state.pointerVY *= 0.82;

      state.rafId = requestAnimationFrame(tick);
    }

    activeState = state;
    state.rafId = requestAnimationFrame(tick);
  }

  window.ConradHeroOcean = {
    mount: mount,
    destroy: destroyActive
  };
})();
