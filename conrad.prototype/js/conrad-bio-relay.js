/**
 * Conrad Prototype — Bio-Relay Real-Time 3D WebGL Scrubber
 * Continuous 120 FPS Three.js Engine (BioRelayScene) + Editorial White Left Pillar
 *
 * Scientifically grounded 4-stage chitosan–PAC–anionic PAM + solidification visualization:
 *   Stage 1: Chitosan (0.5%) charge neutralisation & primary micro-floc nucleation
 *   Stage 2: Polyaluminum chloride (PAC, 10 mg/mL) rapid coagulation into dense micro-clumps
 *   Stage 3: Anionic PAM (25 mg/mL) long-chain bridging into 100–500 μm macro-flocs
 *   Stage 4: 20% active mineral solidification powder (kaolin/MgO/CaCl₂) & seabed settling
 */

(function () {
  'use strict';

  /* ─── Constants ──────────────────────────────────────────────── */
  var NUM_STAGES   = 4;
  var TRACK_ID     = 'bio-relay-track';
  var STICKY_ID    = 'bio-relay-sticky';
  var CANVAS_ID    = 'bio-relay-canvas';

  /* Stage descriptions — English across both Global and China editions */
  function getActiveStageData() {
    var m = (window.Conrad && window.Conrad.METRICS) || {};
    var chi = m.chitosanOptimal || '0.5 mL of 0.5% (12.5 mg/L)';
    var pac = m.pacOptimal || '1.0 mL of 10 mg/mL (50 mg/L)';
    var pam = m.pamOptimal || '1.0 mL of 25 mg/mL (125 mg/L)';
    var sol = m.solidifierOptimal || '80 mg / 20% dry kaolin mass';
    return [
      {
        num:     '01',
        heading: 'Chitosan Charge Binding',
        desc:    'Chitosan (' + chi + ') binds negative kaolin clay in 35‰ seawater, starting micro-flocs and cutting synthetic dose.',
        tags:    ['Chitosan 0.5%', 'Micro-Floc Aid']
      },
      {
        num:     '02',
        heading: 'PAC Coagulation',
        desc:    'Polyaluminum chloride (' + pac + ') aggressively cancels remaining charge to form tight, dense micro-clumps.',
        tags:    ['PAC 10 mg/mL', 'Charge Neutralisation']
      },
      {
        num:     '03',
        heading: 'Anionic PAM Bridging',
        desc:    'Long-chain anionic PAM (' + pam + ') bridges micro-clumps into dense 100–500 μm macro-flocs while expelling pore water.',
        tags:    ['Anionic PAM 25 mg/mL', '93.2% Clearer']
      },
      {
        num:     '04',
        heading: 'Solidification & Settling',
        desc:    'Active mineral powder (' + sol + ') stabilises the deposit on the seabed — 620 → 42 NTU (5.6 cm drop in 5 min).',
        tags:    ['20% Solidifier', '42 NTU · 5 min']
      }
    ];
  }

  function getMainTitle() {
    return 'Chitosan–PAC–PAM Mechanism';
  }

  /* ─── DOM Template Generator ─────────────────────────────────── */
  function buildTrackHTML() {
    var stageData = getActiveStageData();
    var mainTitle = getMainTitle();

    return [
      '<div id="' + TRACK_ID + '">',
      '  <section id="' + STICKY_ID + '">',
      '    <canvas id="' + CANVAS_ID + '" class="relay-canvas"></canvas>',
      '',
      '    <!-- Left Text Pillar (Pure Editorial Monochrome White Typography) -->',
      '    <div class="relay-hud-pillar">',
      '      <h2 class="hud-main-title">' + mainTitle + '</h2>',
      '',
      '      <div class="hud-step-container">',
      stageData.map(function (s, i) {
        return [
          '        <div class="relay-step-text' + (i === 0 ? ' active' : '') + '" data-step="' + i + '">',
          '          <div class="relay-step-heading relay-line">' + s.num + ' // ' + s.heading + '</div>',
          '          <p class="relay-step-desc relay-line">' + s.desc + '</p>',
          '        </div>'
        ].join('\n');
      }).join('\n'),
      '      </div>',
      '',
      '      <!-- Monochrome White Scrubber Navigation -->',
      '      <div class="hud-scrubber-row">',
      '        <div class="relay-progress-container">',
      '          <div class="relay-arrow-indicator" id="relay-arrow">',
      '            <svg width="12" height="8" viewBox="0 0 12 8" fill="none">',
      '              <polygon points="6,8 0,0 12,0" fill="#ffffff"/>',
      '            </svg>',
      '          </div>',
      '          <div class="relay-cells">',
      [0,1,2,3].map(function (i) {
        return '            <div class="relay-cell' + (i === 0 ? ' active' : '') + '" data-step="' + i + '"><div class="relay-cell-fill"></div></div>';
      }).join('\n'),
      '          </div>',
      '        </div>',
      '        <div class="relay-nav">',
      '          <button id="relay-prev" class="relay-btn" aria-label="Previous stage">&lt;</button>',
      '          <button id="relay-next" class="relay-btn" aria-label="Next stage">&gt;</button>',
      '        </div>',
      '      </div>',
      '    </div>',
      '  </section>',
      '</div>'
    ].join('\n');
  }

  /* ─── State ──────────────────────────────────────────────────── */
  var currentStep        = 0;
  var lastStep           = -1;
  var eventsBound        = false;
  var globalEventsBound  = false;
  var domCache           = {};
  var captionTimeline    = null;
  var bioRelayScene      = null;
  var sceneLoading       = false;
  var visibilityObserver = null;
  var trackVisible       = false;

  /* ─── Route Guard & Helpers ──────────────────────────────────── */
  function isHomeRoute() {
    if (window.Conrad && window.Conrad.route && typeof window.Conrad.route.isHome === 'function') {
      return window.Conrad.route.isHome();
    }
    if (typeof window.getAppPath === 'function') {
      return window.getAppPath() === '/';
    }
    var p = window.location.pathname.replace(/\/$/, '') || '/';
    if (p.startsWith('/conradtemplate')) p = p.substring(15).replace(/\/$/, '') || '/';
    if (p.startsWith('/cn')) p = p.substring(3).replace(/\/$/, '') || '/';
    return p === '/' || p === '/index.html' || p === '';
  }

  function isNodeValid(node) {
    return node && node.parentNode && document.contains(node);
  }

  /* ─── Arrow Translation (Aligned with Bolded Line) ───────────── */
  function getArrowX(stepIndex) {
    if (!domCache.progressContainer) {
      domCache.progressContainer = document.querySelector('#' + STICKY_ID + ' .relay-progress-container');
    }
    var container = domCache.progressContainer;
    if (!container) return 0;
    return ((stepIndex + 0.5) / NUM_STAGES) * container.clientWidth;
  }

  function updateArrow(step, isInitial) {
    if (!domCache.arrow) domCache.arrow = document.getElementById('relay-arrow');
    var arrow = domCache.arrow;
    if (!arrow) return;

    var targetX = getArrowX(step);
    if (window.gsap) {
      gsap.to(arrow, {
        x: targetX,
        duration: isInitial ? 0 : 0.45,
        ease: 'back.out(0.6)',
        overwrite: true
      });
    } else {
      arrow.style.transform = 'translate3d(' + targetX + 'px, 0, 0)';
    }
  }

  /* ─── Mount / Unmount Section ────────────────────────────────── */
  function ensureBioRelaySection() {
    var onHome = isHomeRoute();
    var track  = document.getElementById(TRACK_ID);

    if (!onHome) {
      if (visibilityObserver) {
        visibilityObserver.disconnect();
        visibilityObserver = null;
      }
      trackVisible = false;
      if (bioRelayScene) {
        try { bioRelayScene.dispose(); } catch (e) {}
        bioRelayScene = null;
      }
      sceneLoading = false;
      if (track) track.remove();
      domCache = {};
      eventsBound = false;
      lastStep = -1;
      return;
    }

    var mediaLink  = document.querySelector('.MediaLinkSlice');
    var arsenal    = document.querySelector('.ArsenalSlice');

    if (!mediaLink && !arsenal) return;

    var newlyMounted = false;
    if (!track) {
      domCache = {};
      eventsBound = false;
      lastStep = -1;
      var w = document.createElement('div');
      w.innerHTML = buildTrackHTML();
      track = w.firstElementChild;

      if (mediaLink) {
        mediaLink.parentNode.insertBefore(track, mediaLink);
      } else if (arsenal && arsenal.nextSibling) {
        arsenal.parentNode.insertBefore(track, arsenal.nextSibling);
      } else if (arsenal) {
        arsenal.parentNode.appendChild(track);
      }
      newlyMounted = true;
    }

    var canvas = document.getElementById(CANVAS_ID);
    var initBioRelayScene = function () {
      if (!canvas || bioRelayScene || sceneLoading || !isHomeRoute() || !document.contains(canvas)) return;
      sceneLoading = true;
      Conrad.loadEngine('/bio-relay-engine.js').then(function (mod) {
        if (!isHomeRoute() || !document.contains(canvas)) {
          sceneLoading = false;
          return;
        }
        bioRelayScene = new mod.BioRelayScene(canvas);
        bioRelayScene.setSize(window.innerWidth, window.innerHeight);
        if (!trackVisible) {
          bioRelayScene.setPaused(true);
        }
        sceneLoading = false;
        updateScroll();
      }).catch(function (err) {
        sceneLoading = false;
        console.error('[bio-relay 3D scene init error]', err);
      });
    };

    if (canvas && !visibilityObserver) {
      if ('IntersectionObserver' in window) {
        var armObserver = function () {
          if (visibilityObserver || !isHomeRoute() || !document.contains(track)) return;
          visibilityObserver = Conrad.ui.observeVisibility(track, function (visible) {
            trackVisible = visible;
            if (trackVisible) {
              if (!bioRelayScene && !sceneLoading) {
                initBioRelayScene();
              } else if (bioRelayScene && typeof bioRelayScene.setPaused === 'function') {
                bioRelayScene.setPaused(false);
              }
            } else if (bioRelayScene && typeof bioRelayScene.setPaused === 'function') {
              bioRelayScene.setPaused(true);
            }
          }, { rootMargin: '250px 0px' });
        };
        // Defer 3D engine import until browser is idle so initial hero/CSS/app hydration isn't starved
        if ('requestIdleCallback' in window) {
          window.requestIdleCallback(armObserver, { timeout: 1500 });
        } else {
          setTimeout(armObserver, 350);
        }
      } else {
        trackVisible = true;
        initBioRelayScene();
      }
    }

    bindEvents();
    updateScroll();

    if (newlyMounted && window.Global && Global.lenis) {
      Global.lenis.resize();
    }
  }

  /* ─── Scroll & Navigation Events ─────────────────────────────── */
  function bindEvents() {
    if (eventsBound) return;
    eventsBound = true;

    if (!domCache.prevBtn) domCache.prevBtn = document.getElementById('relay-prev');
    if (!domCache.nextBtn) domCache.nextBtn = document.getElementById('relay-next');
    var prevBtn = domCache.prevBtn;
    var nextBtn = domCache.nextBtn;
    if (prevBtn) prevBtn.addEventListener('click', function () { goToStep(currentStep - 1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { goToStep(currentStep + 1); });

    /* Progress-cell click */
    var cells = document.querySelectorAll('#' + STICKY_ID + ' .relay-cell');
    cells.forEach(function (c) {
      c.addEventListener('click', function () {
        var s = parseInt(c.getAttribute('data-step'), 10);
        goToStep(s);
      });
    });

    if (!globalEventsBound) {
      globalEventsBound = true;

      /* LENIS SCROLL BINDING */
      if (window.Global && Global.lenis) {
        Global.lenis.on('scroll', updateScroll);
      } else {
        window.addEventListener('scroll', updateScroll, { passive: true });
      }

      /* Window resize: recalculate arrow targetX & WebGL viewport */
      window.addEventListener('resize', function () {
        domCache.progressContainer = null;
        if (bioRelayScene) {
          bioRelayScene.setSize(window.innerWidth, window.innerHeight);
        }
        updateArrow(currentStep, true);
      }, { passive: true });

      window.addEventListener('conrad-locationchange', ensureBioRelaySection);
      window.addEventListener('popstate', ensureBioRelaySection);
    }
  }

  function updateScroll() {
    var track = document.getElementById(TRACK_ID);
    if (!track) return;

    var rect = track.getBoundingClientRect();
    var windowH = window.innerHeight;
    var totalScroll = track.offsetHeight - windowH;
    if (totalScroll <= 0) return;

    var scrolled = -rect.top;
    var progress = Math.max(0, Math.min(1, scrolled / totalScroll));

    updateUI(progress);
  }

  function goToStep(targetStep) {
    var s = Math.max(0, Math.min(NUM_STAGES - 1, targetStep));
    var track = document.getElementById(TRACK_ID);
    if (!track) return;

    var targetP = (s + 0.5) / NUM_STAGES;
    var windowH = window.innerHeight;
    var totalScroll = track.offsetHeight - windowH;
    var trackTop = track.getBoundingClientRect().top + window.pageYOffset;
    var targetScrollTop = trackTop + targetP * totalScroll;

    if (window.Global && Global.lenis && typeof Global.lenis.scrollTo === 'function') {
      Global.lenis.scrollTo(targetScrollTop, { duration: 0.9 });
    } else {
      window.scrollTo({ top: targetScrollTop, behavior: 'smooth' });
    }
  }

  /* ─── UI State & Progress Bar Updates ────────────────────────── */
  function updateUI(progress) {
    var p = progress;
    var t = Math.max(0, Math.min(NUM_STAGES, p * NUM_STAGES));
    var step = Math.min(NUM_STAGES - 1, Math.floor(t));

    currentStep = step;

    // Fractional progress in each stage cell
    var uArr = [0, 0, 0, 0];
    for (var i = 0; i < NUM_STAGES; i++) {
      uArr[i] = Math.max(0, Math.min(1, t - i));
    }

    if (bioRelayScene) {
      bioRelayScene.setProgress(p, uArr);
    }

    /* 1. Update cell fills & active states */
    if (!domCache.cells) {
      domCache.cells = document.querySelectorAll('#' + STICKY_ID + ' .relay-cell');
      domCache.cellFills = [];
      domCache.cells.forEach(function (c) {
        domCache.cellFills.push(c.querySelector('.relay-cell-fill'));
      });
    }

    domCache.cells.forEach(function (cell, i) {
      if (i === step) {
        cell.classList.add('active');
      } else {
        cell.classList.remove('active');
      }
      var fill = domCache.cellFills[i];
      if (fill) {
        fill.style.transform = 'scaleX(' + uArr[i].toFixed(4) + ')';
      }
    });

    /* 2. Step change trigger (Arrow Translation & Staggered Text Reveal) */
    if (step !== lastStep) {
      var isInitial = (lastStep === -1);
      lastStep = step;

      updateArrow(step, isInitial);

      if (!domCache.allStepTexts) {
        domCache.allStepTexts = document.querySelectorAll('#' + STICKY_ID + ' .relay-step-text');
        domCache.allStepLines = [];
        domCache.allStepTexts.forEach(function (el, idx) {
          domCache.allStepLines[idx] = el.querySelectorAll('.relay-line');
        });
      }
      var allStepTexts = domCache.allStepTexts;

      if (window.gsap) {
        if (captionTimeline) captionTimeline.kill();
        captionTimeline = gsap.timeline();

        allStepTexts.forEach(function (el, idx) {
          var lines = domCache.allStepLines[idx];
          if (idx === step) {
            el.classList.add('active');
            if (isInitial) {
              gsap.set(lines, { y: 0, opacity: 1 });
            } else {
              captionTimeline.fromTo(lines,
                { y: 12, opacity: 0 },
                { y: 0, opacity: 1, duration: 0.45, stagger: 0.08, ease: 'power2.out' },
                0.05
              );
            }
          } else {
            el.classList.remove('active');
            gsap.set(lines, { y: 12, opacity: 0 });
          }
        });
      } else {
        allStepTexts.forEach(function (el, idx) {
          if (idx === step) {
            el.classList.add('active');
          } else {
            el.classList.remove('active');
          }
        });
      }

      /* Nav buttons disabled state */
      if (!domCache.prevBtn) domCache.prevBtn = document.getElementById('relay-prev');
      if (!domCache.nextBtn) domCache.nextBtn = document.getElementById('relay-next');
      if (domCache.prevBtn) domCache.prevBtn.disabled = (step === 0);
      if (domCache.nextBtn) domCache.nextBtn.disabled = (step === NUM_STAGES - 1);
    }
  }

  /* ─── Polling Initializer & Lifecycle ─────────────────────────── */
  window.ensureBioRelaySection = ensureBioRelaySection;
  if (window.Conrad) {
    window.Conrad.ensureBioRelaySection = ensureBioRelaySection;
  }

  setInterval(ensureBioRelaySection, 250);

  if (window.Conrad && Conrad.onReady) {
    Conrad.onReady(ensureBioRelaySection);
  } else if (document.readyState === 'complete' || document.readyState === 'interactive') {
    ensureBioRelaySection();
  } else {
    window.addEventListener('DOMContentLoaded', ensureBioRelaySection);
    window.addEventListener('load', ensureBioRelaySection);
  }

})();
