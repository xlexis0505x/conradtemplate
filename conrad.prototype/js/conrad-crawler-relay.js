/**
 * Conrad Prototype — Crawler Deployment Scroll-Scrubbed Video Section (/technology)
 * Placed between the 3 interactive 3D hardware cards and "02 // FORMULATION & LAB DATA".
 * Matches the Home Page Bio-Relay editorial white left pillar HUD & 4-stage scrubber identically.
 */
(function () {
  "use strict";

  var TRACK_ID = "crawler-relay-track";
  var STICKY_ID = "crawler-relay-sticky";
  var VIDEO_ID = "crawler-relay-video";
  var NUM_STAGES = 4;

  // Normalized time boundaries matching the exact 20.00 s video cuts:
  // 0.00-5.00s (Shot 01), 5.00-11.00s (Shot 02), 11.00-15.00s (Shot 03), 15.00-20.00s (Shot 04)
  var BOUNDS = [0.0, 0.25, 0.55, 0.75, 1.0];

  var STAGES = [
    {
      num: "01",
      heading: "Seabed Collection & Plume",
      desc: "A mining crawler gathers nodules along the abyssal plain, lifting fine kaolin clay into a trailing discharge plume."
    },
    {
      num: "02",
      heading: "Sequential Three-Reagent Dosing",
      desc: "The onboard 5-port diffuser sequentially doses chitosan, PAC, and anionic PAM straight into the crawler's discharge wake."
    },
    {
      num: "03",
      heading: "Dense Floc Aggregation",
      desc: "Neutralised clay rapidly binds into compact 100–500 μm macro-flocs — cutting turbidity 93.2% (620 → 42 NTU) in 5 minutes."
    },
    {
      num: "04",
      heading: "Contained Settling Wake",
      desc: "Weighted flocs settle back onto the track, reinforced by a thermally activated mineral blend to resist bottom currents."
    }
  ];

  var currentStep = 0;
  var lastStep = -1;
  var targetProgress = 0;
  var smoothProgress = 0;
  var rafId = null;
  var domCache = {};
  var eventsBound = false;
  var scrollBound = false;

  function qUrl(p) {
    return (window.qualifyAssetUrl ? window.qualifyAssetUrl(p) : p);
  }

  function buildHTML() {
    var ver = (window.Conrad && Conrad.ASSET_VER) || "20261222";
    var videoSrc = qUrl("/assets/video/crawler-plume-scrub.mp4?v=" + ver);
    var posterSrc = qUrl("/assets/video/crawler-plume-poster.jpg?v=" + ver);

    return [
      '<div id="' + TRACK_ID + '">',
      '  <section id="' + STICKY_ID + '">',
      '    <video id="' + VIDEO_ID + '" data-conrad-allow-video="true" muted playsinline preload="metadata" poster="' + posterSrc + '">',
      '      <source src="' + videoSrc + '" type="video/mp4" />',
      '    </video>',
      '    <div class="crawler-relay-scrim" aria-hidden="true"></div>',
      '',
      '    <div class="relay-hud-pillar">',
      '      <p class="crawler-relay-kicker">01B // IN-PLUME FIELD SEQUENCE</p>',
      '      <h2 class="hud-main-title">Crawler-Released<br />Plume Control</h2>',
      '',
      '      <div class="hud-step-container">',
      STAGES.map(function (s, i) {
        return [
          '        <div class="relay-step-text' + (i === 0 ? " active" : "") + '" data-step="' + i + '">',
          '          <div class="relay-step-heading">' + s.num + " // " + s.heading + "</div>",
          '          <p class="relay-step-desc">' + s.desc + "</p>",
          "        </div>"
        ].join("\n");
      }).join("\n"),
      "      </div>",
      "",
      '      <div class="hud-scrubber-row">',
      '        <div class="relay-progress-container">',
      '          <div class="relay-arrow-indicator" id="crawler-relay-arrow">',
      '            <svg width="12" height="8" viewBox="0 0 12 8" fill="none">',
      '              <polygon points="6,8 0,0 12,0" fill="#ffffff"/>',
      "            </svg>",
      "          </div>",
      '          <div class="relay-cells">',
      [0, 1, 2, 3].map(function (i) {
        return '            <div class="relay-cell' + (i === 0 ? " active" : "") + '" data-step="' + i + '"><div class="relay-cell-fill"></div></div>';
      }).join("\n"),
      "          </div>",
      "        </div>",
      '        <div class="relay-nav">',
      '          <button id="crawler-relay-prev" class="relay-btn" aria-label="Previous stage">&lt;</button>',
      '          <button id="crawler-relay-next" class="relay-btn" aria-label="Next stage">&gt;</button>',
      "        </div>",
      "      </div>",
      "    </div>",
      "  </section>",
      "</div>"
    ].join("\n");
  }

  function stepFromProgress(p) {
    for (var i = 0; i < NUM_STAGES; i++) {
      if (p < BOUNDS[i + 1]) return i;
    }
    return NUM_STAGES - 1;
  }

  function updateArrow(step, immediate) {
    var arrow = domCache.arrow;
    var container = domCache.progressContainer;
    if (!arrow || !container) return;
    var targetX = ((step + 0.5) / NUM_STAGES) * container.clientWidth;
    if (window.gsap && !immediate) {
      gsap.to(arrow, { x: targetX, duration: 0.42, ease: "back.out(0.6)", overwrite: true });
    } else {
      arrow.style.transform = "translate3d(" + targetX + "px, 0, 0)";
    }
  }

  function applyHUD(p) {
    var step = stepFromProgress(p);
    currentStep = step;

    if (domCache.cellFills) {
      for (var i = 0; i < NUM_STAGES; i++) {
        var span = Math.max(0.001, BOUNDS[i + 1] - BOUNDS[i]);
        var u = Math.max(0, Math.min(1, (p - BOUNDS[i]) / span));
        if (domCache.cellFills[i]) {
          domCache.cellFills[i].style.transform = "scaleX(" + u.toFixed(4) + ")";
        }
        if (domCache.cells && domCache.cells[i]) {
          domCache.cells[i].classList.toggle("active", i === step);
        }
      }
    }

    if (step !== lastStep) {
      lastStep = step;
      if (domCache.steps) {
        domCache.steps.forEach(function (el, idx) {
          el.classList.toggle("active", idx === step);
        });
      }
      if (domCache.prevBtn) domCache.prevBtn.disabled = (step === 0);
      if (domCache.nextBtn) domCache.nextBtn.disabled = (step === NUM_STAGES - 1);
      updateArrow(step, false);
    }
  }

  function readScrollProgress() {
    var track = domCache.track;
    if (!track || !document.contains(track)) return 0;
    var rect = track.getBoundingClientRect();
    var scrollable = Math.max(1, track.offsetHeight - window.innerHeight);
    return Math.max(0, Math.min(1, -rect.top / scrollable));
  }

  function tick() {
    if (!domCache.track || !document.contains(domCache.track)) {
      rafId = null;
      return;
    }

    smoothProgress += (targetProgress - smoothProgress) * 0.14;
    if (Math.abs(targetProgress - smoothProgress) < 0.0005) {
      smoothProgress = targetProgress;
    }

    applyHUD(smoothProgress);

    var video = domCache.video;
    if (video && video.readyState >= 1 && isFinite(video.duration) && video.duration > 0) {
      var targetTime = Math.min(video.duration - 0.04, Math.max(0, smoothProgress * video.duration));
      if (!video.seeking && Math.abs(video.currentTime - targetTime) > 0.025) {
        try { video.currentTime = targetTime; } catch (e) {}
      }
    }

    if (Math.abs(targetProgress - smoothProgress) > 0.0005 || (video && video.seeking)) {
      rafId = requestAnimationFrame(tick);
    } else {
      rafId = null;
    }
  }

  function scheduleTick() {
    if (rafId === null) rafId = requestAnimationFrame(tick);
  }

  function onScroll() {
    if (!domCache.track || !document.contains(domCache.track)) return;
    targetProgress = readScrollProgress();
    scheduleTick();
  }

  function scrollToStep(stepIdx) {
    var track = domCache.track;
    if (!track) return;
    var clamped = Math.max(0, Math.min(NUM_STAGES - 1, stepIdx));
    var midP = (BOUNDS[clamped] + BOUNDS[clamped + 1]) * 0.5;
    if (clamped === 0) midP = 0.02;
    if (clamped === NUM_STAGES - 1) midP = 0.94;
    var topPos = track.getBoundingClientRect().top + window.pageYOffset;
    var scrollable = Math.max(1, track.offsetHeight - window.innerHeight);
    var destY = topPos + midP * scrollable;

    if (window.Global && Global.lenis && typeof Global.lenis.scrollTo === "function") {
      Global.lenis.scrollTo(destY, { duration: 0.75 });
    } else {
      window.scrollTo({ top: destY, behavior: "smooth" });
    }
  }

  function bindEvents(track) {
    if (eventsBound) return;
    eventsBound = true;

    domCache.track = track;
    domCache.video = track.querySelector("#" + VIDEO_ID);
    domCache.arrow = track.querySelector("#crawler-relay-arrow");
    domCache.progressContainer = track.querySelector(".relay-progress-container");
    domCache.cells = track.querySelectorAll(".relay-cell");
    domCache.cellFills = track.querySelectorAll(".relay-cell-fill");
    domCache.steps = track.querySelectorAll(".relay-step-text");
    domCache.prevBtn = track.querySelector("#crawler-relay-prev");
    domCache.nextBtn = track.querySelector("#crawler-relay-next");

    if (domCache.prevBtn) {
      domCache.prevBtn.addEventListener("click", function () { scrollToStep(currentStep - 1); });
    }
    if (domCache.nextBtn) {
      domCache.nextBtn.addEventListener("click", function () { scrollToStep(currentStep + 1); });
    }
    if (domCache.cells) {
      domCache.cells.forEach(function (cell) {
        cell.addEventListener("click", function () {
          var idx = parseInt(cell.getAttribute("data-step"), 10);
          if (!isNaN(idx)) scrollToStep(idx);
        });
      });
    }

    if (domCache.video) {
      domCache.video.pause();
      domCache.video.addEventListener("loadedmetadata", function () {
        scheduleTick();
      });
      domCache.video.addEventListener("seeked", function () {
        if (Math.abs(targetProgress - smoothProgress) > 0.001) {
          scheduleTick();
        }
      });
      if ("IntersectionObserver" in window && track) {
        var videoObs = new IntersectionObserver(function (entries) {
          if (entries.some(function (e) { return e.isIntersecting; })) {
            var v = domCache.video;
            if (v && v.preload !== "auto" && v.readyState < 3) {
              v.preload = "auto";
              try { v.load(); } catch (e) {}
            }
            videoObs.disconnect();
          }
        }, { rootMargin: "600px 0px" });
        videoObs.observe(track);
      }
    }

    if (!scrollBound) {
      scrollBound = true;
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", function () {
        updateArrow(currentStep, true);
        onScroll();
      }, { passive: true });
    }

    targetProgress = smoothProgress = readScrollProgress();
    applyHUD(smoothProgress);
    updateArrow(currentStep, true);
    scheduleTick();
  }

  function ensureCrawlerRelaySection(onTech, beforeNode) {
    var existing = document.getElementById(TRACK_ID);
    if (!onTech) {
      if (rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
      if (existing) {
        var v = existing.querySelector("video");
        if (v) { try { v.pause(); v.removeAttribute("src"); v.load(); } catch (e) {} }
        existing.remove();
      }
      domCache = {};
      eventsBound = false;
      lastStep = -1;
      return;
    }

    if (!beforeNode || !beforeNode.parentNode) return;

    if (!existing) {
      var w = document.createElement("div");
      w.innerHTML = buildHTML();
      existing = w.firstElementChild;
      beforeNode.parentNode.insertBefore(existing, beforeNode);
      eventsBound = false;
      lastStep = -1;
      bindEvents(existing);
      if (window.Global && Global.lenis) Global.lenis.resize();
    } else if (existing.nextElementSibling !== beforeNode) {
      beforeNode.parentNode.insertBefore(existing, beforeNode);
      if (window.Global && Global.lenis) Global.lenis.resize();
    }
  }

  window.Conrad = window.Conrad || {};
  window.Conrad.ensureCrawlerRelaySection = ensureCrawlerRelaySection;
})();
