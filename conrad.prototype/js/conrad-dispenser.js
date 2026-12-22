/**
 * Conrad Prototype — Dual 3D Dispenser Showcase UI (50/50 Side-by-Side Cards)
 *
 * Left card  : Portable Settling-Solidification Dispenser (bench & field carrier)
 * Right card : Crawler-Mounted Subsea Dosing Module (6,000 m deep-sea mining crawler carrier)
 *
 * Both cards share the exact same chamfered card styling, live 3D preview, and continuous
 * shared-element fullscreen viewer transition (5-vertex chamfered polygon backdrop + canvas
 * transform + smooth text fade + same-button / white-space unselect).
 */

(function() {
  var TRANSITION_MS = 620;
  var TRANSITION_EASE = "cubic-bezier(0.22, 1, 0.36, 1)";
  var MODEL_VER = (window.Conrad && Conrad.ASSET_VER) || "20261206";

  var sceneInstance = null;          // shared fullscreen viewer scene
  var previewScenes = {};            // { portable: DispenserScene, crawler: DispenserScene }
  var activeVariant = "portable";    // currently open modal variant
  var modalPromise = null;
  var previewObserver = null;
  var variationsObserver = null;
  var engineModulePromise = null;
  var engineMod = null;
  var dialogEl = null;
  var modalKickerEl = null;
  var modalTitleEl = null;
  var hotspotsLayerEl = null;
  var partsListEl = null;
  var hotspotButtons = {};
  var partButtons = {};
  var detailTitleEl = null;
  var detailDescEl = null;
  var resizeHandler = null;
  var visibilityHandler = null;
  var transitioning = false;
  var activeAnims = [];
  var revealTimer = null;

  var VARIANTS = {
    portable: {
      key: "portable",
      canvasId: "conrad-var-dispenser-canvas",
      ariaLabel: "Inspect 3D Portable Settling-Solidification Dispenser",
      modelUrl: "/models/dispenser.glb?v=" + MODEL_VER,
      kicker: "01 // PORTABLE CARRIER · BENCH & FIELD PROTOTYPE",
      title: "Portable Settling-Solidification Dispenser",
      specs: {
        "CAD ENVELOPE": "557 × 525 × 336 mm (Portable Sled · Anodized Shell)",
        "OPERATIONAL SCOPE": "Bench & Coastal Lab Test Carrier",
        "DISCHARGE VELOCITY": "< 0.3 m/s (Downward Flared Dispersion Nozzle)",
        "TURBIDITY & SETTLING": "93.2% Drop (620 → 42 NTU) · 5.6 cm / 5 min (35‰ Seawater)",
        "DOSING CHEMISTRY": "Chitosan (0.5%) · PAC (10 mg/mL) · Anionic PAM (25 mg/mL)",
        "REGULATORY TARGET": "ISA Draft Exploitation Reg. 44 & SBMA G09 Baseline"
      },
      parts: [
        { id: "housing", label: "Sealed Housing", desc: "Anodised shell with gasketed lid and rubber-footed bench sled." },
        { id: "cartridges", label: "Reagent Cartridges", desc: "Three quick-swap canisters for chitosan (0.5%), PAC (10 mg/mL), and anionic PAM (25 mg/mL)." },
        { id: "pump", label: "Metering Pumps", desc: "Tri-channel dosing ports holding exact feed ratios." },
        { id: "mix", label: "Rapid-Mix Chamber", desc: "Inline vortex chamber for fast charge binding and bridging." },
        { id: "nozzle", label: "Dispersion Nozzle", desc: "Flared outlet seeding disturbed sediment plumes evenly." },
        { id: "sensor", label: "Turbidity Sensor", desc: "Optical/acoustic pod tracking plume density and settling." },
        { id: "handle", label: "Carry Handle", desc: "Rubberised bridge handle for single-operator field handling." }
      ]
    },
    crawler: {
      key: "crawler",
      canvasId: "conrad-var-crawler-canvas",
      ariaLabel: "Inspect 3D Crawler-Mounted Subsea Dosing Module",
      modelUrl: "/models/crawler-dispenser.glb?v=" + MODEL_VER,
      kicker: "02 // CRAWLER CARRIER · 6,000 M SUBSEA MODULE",
      title: "Crawler-Mounted Subsea Dosing Module",
      specs: {
        "CAD ENVELOPE": "828 × 512 × 496 mm (Rear Crawler Saddle Module)",
        "TARGET DEPTH": "Up to 6,000 m (Titanium & Anodized Alloy Frame)",
        "DISCHARGE VELOCITY": "< 0.3 m/s (5-Port Wide-Span Wake Diffuser Bar)",
        "TURBIDITY & SETTLING": "93.2% Drop (620 → 42 NTU) · 100–500 μm Flocs + 20% Solidifier",
        "ACOUSTIC MONITORING": "75 kHz / 300 kHz Dual ADCP + Optical Turbidity Pod",
        "DOSING CHEMISTRY": "High-Capacity Cartridges (Chitosan · PAC · Anionic PAM)"
      },
      parts: [
        { id: "chassis", label: "Mining Crawler", desc: "Tracked nodule crawler carrying the dosing module over its discharge wake." },
        { id: "tanks", label: "Reagent Cartridges", desc: "Three high-capacity bayonet canisters for chitosan, PAC, and anionic PAM." },
        { id: "pumps", label: "Dosing Manifold", desc: "Tri-channel subsea manifold with proportional solenoids and stainless headers." },
        { id: "intake", label: "Wake Vortex Mixer", desc: "Inline exhaust shroud with static vortex ribs for fast dispersion." },
        { id: "diffuser", label: "Benthic Diffuser Bar", desc: "5-port titanium bar seeding disturbed wakes below 0.3 m/s." },
        { id: "adcp", label: "Dual ADCP Array", desc: "75 / 300 kHz acoustic Doppler and turbidity array for dosing feedback." },
        { id: "umbilical", label: "ROV Bail & Umbilical", desc: "Dual titanium recovery arches with wet-mate power and fiber junction." }
      ]
    },
    cartridges: {
      key: "cartridges",
      canvasId: "conrad-var-cartridges-canvas",
      ariaLabel: "Inspect 3D Modular Ternary Reagent Cartridges",
      modelUrl: "/models/cartridges.glb?v=" + MODEL_VER,
      kicker: "03 // CONSUMABLE PAYLOAD · CHITOSAN · PAC · PAM",
      title: "Modular Reagent Cartridges",
      specs: {
        "CAD ENVELOPE": "164 × 444 × 164 mm per Bayonet Canister",
        "OPTIMAL DOSE (200 mL)": "0.5 mL Chitosan · 1.0 mL PAC · 1.0 mL Anionic PAM",
        "TURBIDITY & SETTLING": "93.2% Drop (620 → 42 NTU) · 5.6 cm / 5 min Settling",
        "SOLIDIFIER ADDITION": "20% (80 mg): 85% Calcined Kaolin · 10% MgO · 5% CaCl₂",
        "DOSING CHEMISTRY": "Chitosan (0.5%) · PAC (10 mg/mL) · Anionic PAM (25 mg/mL)",
        "UNIT REAGENT COST": "US$0.24–0.73 / m³ (~US$1.20 / m³ incl. energy & labour)"
      },
      parts: [
        { id: "chitosan", label: "Chitosan (0.5%)", desc: "Bio-based aid (0.5 mL / 12.5 mg/L) initiating clay charge neutralisation and cutting PAC/PAM doses." },
        { id: "pac", label: "PAC (10 mg/mL)", desc: "Polyaluminum chloride (1.0 mL / 50 mg/L) neutralising remaining charge to form dense micro-clumps." },
        { id: "pam", label: "Anionic PAM (25 mg/mL)", desc: "Long polymer chains (1.0 mL / 125 mg/L) bridging clumps into dense 100–500 μm macro-flocs." }
      ]
    }
  };

  function getVariantData(key) {
    var v = VARIANTS[key] || VARIANTS.portable;
    if (key === "portable") {
      var globalTech = (window.Conrad && Conrad.CONTENT_GLOBAL && Conrad.CONTENT_GLOBAL.tech) || {};
      var tech = (window.Conrad && Conrad.content && Conrad.content.get("tech")) || {};
      var prod = (tech && tech.product) || globalTech.product || {};
      return {
        key: v.key,
        canvasId: v.canvasId,
        ariaLabel: v.ariaLabel,
        modelUrl: v.modelUrl,
        kicker: prod.kicker || v.kicker,
        title: prod.title || v.title,
        specs: v.specs,
        parts: (prod.parts && prod.parts.length) ? prod.parts : v.parts
      };
    }
    return v;
  }

  function getEngineConfig(key, mod) {
    var v = VARIANTS[key] || VARIANTS.portable;
    if (key === "crawler") {
      return {
        modelUrl: v.modelUrl,
        presets: mod.CRAWLER_PART_PRESETS,
        defaultView: mod.CRAWLER_DEFAULT_VIEW,
        previewDist: mod.CRAWLER_PREVIEW_DIST
      };
    }
    if (key === "cartridges") {
      return {
        modelUrl: v.modelUrl,
        presets: mod.CARTRIDGES_PART_PRESETS,
        defaultView: mod.CARTRIDGES_DEFAULT_VIEW,
        previewDist: mod.CARTRIDGES_PREVIEW_DIST
      };
    }
    return {
      modelUrl: v.modelUrl,
      presets: mod.PART_PRESETS,
      defaultView: mod.DEFAULT_VIEW,
      previewDist: mod.PREVIEW_DIST
    };
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  function loadEngineModule() {
    if (!engineModulePromise) {
      engineModulePromise = Conrad.loadEngine("/dispenser-engine.js", MODEL_VER).then(function(mod) { engineMod = mod; return mod; });
    }
    return engineModulePromise;
  }

  function syncCardChamfers() {
    var cards = document.querySelectorAll(".ProductVariationsSlice .ProductVariationsCard");
    cards.forEach(function(card) {
      var w = card.offsetWidth;
      var h = card.offsetHeight;
      if (!w || !h) return;
      var chamfer = h <= 80 ? 12 : 40;
      card.style.setProperty("--clip-path-width", (w - chamfer) + "px");
      card.style.setProperty("--clip-path-height", chamfer + "px");
    });
  }

  function syncPreviewPause() {
    var covered = transitioning || !!(dialogEl && dialogEl.open);
    Object.keys(previewScenes).forEach(function(key) {
      var s = previewScenes[key];
      if (!s) return;
      s.setPaused(covered || document.hidden || !s._inView);
    });
  }

  function ensurePreviewObserver() {
    if (previewObserver || typeof IntersectionObserver === "undefined") return;
    previewObserver = new IntersectionObserver(function(entries) {
      entries.forEach(function(entry) {
        var variant = entry.target.getAttribute("data-dispenser-variant");
        if (variant && previewScenes[variant]) {
          previewScenes[variant]._inView = entry.isIntersecting;
        }
      });
      syncPreviewPause();
    }, { threshold: 0.05 });
  }

  // ---------------------------------------------------------------- UI state
  function resetUI() {
    if (detailTitleEl && detailDescEl) {
      detailTitleEl.textContent = "Interactive 3D Inspection";
      detailDescEl.textContent = "Drag to orbit, scroll or pinch to zoom, or select a key component below to inspect its role.";
    }
    Object.keys(partButtons).forEach(function(id) { partButtons[id].classList.remove("active"); });
    Object.keys(hotspotButtons).forEach(function(id) { hotspotButtons[id].classList.remove("active"); });
  }

  function selectPart(partId, parts) {
    if (sceneInstance && sceneInstance.activePartId === partId) {
      resetUI();
      sceneInstance.clearSelection();
      return;
    }
    var found = parts.find(function(p) { return p.id === partId; });
    if (found && detailTitleEl && detailDescEl) {
      detailTitleEl.textContent = found.label;
      detailDescEl.textContent = found.desc;
    }
    Object.keys(partButtons).forEach(function(id) { partButtons[id].classList.toggle("active", id === partId); });
    Object.keys(hotspotButtons).forEach(function(id) { hotspotButtons[id].classList.toggle("active", id === partId); });
    if (sceneInstance) sceneInstance.focusPart(partId);
  }

  function resetSelection() {
    resetUI();
    if (sceneInstance) sceneInstance.resetView();
  }

  function updateHotspots(states) {
    for (var i = 0; i < states.length; i++) {
      var st = states[i];
      var btn = hotspotButtons[st.id];
      if (!btn) continue;
      if (!st.visible) {
        btn.style.opacity = "0";
        btn.style.pointerEvents = "none";
      } else {
        btn.style.transform = "translate3d(" + st.x.toFixed(1) + "px," + st.y.toFixed(1) + "px,0) translate(-50%,-50%)";
        btn.style.opacity = st.opacity.toFixed(2);
        btn.style.pointerEvents = "auto";
      }
    }
  }

  function populateModalVariant(variantKey) {
    var data = getVariantData(variantKey);
    if (modalKickerEl) modalKickerEl.textContent = data.kicker;
    if (modalTitleEl) modalTitleEl.textContent = data.title;

    if (hotspotsLayerEl) {
      hotspotsLayerEl.innerHTML = "";
      hotspotButtons = {};
      data.parts.forEach(function(part) {
        var hb = el("button", "conrad-dispenser-hotspot", part.label);
        hb.type = "button";
        hb.setAttribute("data-part", part.id);
        hb.style.opacity = "0";
        hb.style.pointerEvents = "none";
        hb.addEventListener("click", function(e) {
          e.stopPropagation();
          selectPart(part.id, data.parts);
        });
        hotspotButtons[part.id] = hb;
        hotspotsLayerEl.appendChild(hb);
      });
    }

    if (partsListEl) {
      partsListEl.innerHTML = "";
      partButtons = {};
      data.parts.forEach(function(part) {
        var pb = el("button", "conrad-dispenser-part-btn", part.label);
        pb.type = "button";
        pb.setAttribute("data-part", part.id);
        pb.addEventListener("click", function() { selectPart(part.id, data.parts); });
        partButtons[part.id] = pb;
        partsListEl.appendChild(pb);
      });
    }

    resetUI();
  }

  // ------------------------------------------------------------ modal build
  function ensureModal() {
    if (dialogEl && dialogEl.isConnected) return dialogEl;

    dialogEl = el("dialog", "conrad-dispenser-dialog");
    dialogEl.id = "conrad-dispenser-dialog";

    var stage = el("div", "conrad-dispenser-stage");
    stage.appendChild(el("div", "conrad-dispenser-bg"));
    var canvasWrap = el("div", "conrad-dispenser-canvas-wrap");
    var canvas = el("canvas", "conrad-dispenser-canvas");
    canvas.id = "conrad-dispenser-canvas";
    canvasWrap.appendChild(canvas);
    stage.appendChild(canvasWrap);

    var topbar = el("div", "conrad-dispenser-topbar");
    var topLeft = el("div", "conrad-dispenser-topbar-left");
    modalKickerEl = el("div", "conrad-dispenser-modal-kicker");
    modalTitleEl = el("div", "conrad-dispenser-modal-title");
    topLeft.appendChild(modalKickerEl);
    topLeft.appendChild(modalTitleEl);

    var actions = el("div", "conrad-dispenser-topbar-actions");
    var resetBtn = el("button", "conrad-dispenser-btn", "RESET VIEW");
    resetBtn.type = "button";
    resetBtn.addEventListener("click", resetSelection);
    var closeBtn = el("button", "conrad-dispenser-btn", "CLOSE [ESC]");
    closeBtn.type = "button";
    closeBtn.id = "conrad-dispenser-close";
    closeBtn.addEventListener("click", closeModal);
    actions.appendChild(resetBtn);
    actions.appendChild(closeBtn);
    topbar.appendChild(topLeft);
    topbar.appendChild(actions);
    stage.appendChild(topbar);

    hotspotsLayerEl = el("div", "conrad-dispenser-hotspots");
    stage.appendChild(hotspotsLayerEl);

    var panel = el("div", "conrad-dispenser-panel");
    partsListEl = el("div", "conrad-dispenser-parts-list");
    panel.appendChild(partsListEl);
    detailTitleEl = el("div", "conrad-dispenser-part-detail-title");
    detailDescEl = el("div", "conrad-dispenser-part-detail-desc");
    panel.appendChild(detailTitleEl);
    panel.appendChild(detailDescEl);
    stage.appendChild(panel);
    stage.appendChild(el("div", "conrad-dispenser-controls-hint", "DRAG TO ORBIT · SCROLL TO ZOOM"));
    dialogEl.appendChild(stage);

    populateModalVariant("portable");

    dialogEl.addEventListener("cancel", function(e) {
      e.preventDefault();
      closeModal();
    });

    document.body.appendChild(dialogEl);
    return dialogEl;
  }

  /** Create the shared fullscreen scene ahead of time (hidden, paused) so opening either card is instant. */
  function warmModal() {
    if (modalPromise) return modalPromise;
    modalPromise = loadEngineModule().then(function(mod) {
      return new Promise(function(resolve) {
        var dlg = ensureModal();
        var canvas = dlg.querySelector("#conrad-dispenser-canvas");
        var cfg = getEngineConfig("portable", mod);
        sceneInstance = new mod.DispenserScene(canvas, {
          width: window.innerWidth,
          height: window.innerHeight,
          modelUrl: cfg.modelUrl,
          presets: cfg.presets,
          defaultView: cfg.defaultView,
          previewDist: cfg.previewDist,
          onHotspotsUpdate: updateHotspots,
          onClearSelection: resetUI,
          onReady: function(s) {
            if (!transitioning && (!dialogEl || !dialogEl.open)) {
              s.setPaused(true);
            }
            if (!s._othersPreloaded) {
              s._othersPreloaded = true;
              // Preload crawler & cartridges models during idle time without switching active model
              var preloadOthers = function() {
                if (!sceneInstance || sceneInstance !== s) return;
                s.preloadModel(VARIANTS.crawler.modelUrl);
                s.preloadModel(VARIANTS.cartridges.modelUrl);
              };
              if ("requestIdleCallback" in window) {
                window.requestIdleCallback(preloadOthers, { timeout: 2500 });
              } else {
                setTimeout(preloadOthers, 1200);
              }
            }
            resolve(s);
          }
        });
      });
    }).catch(function(err) {
      console.error("[dispenser] Failed to prepare 3D viewer:", err);
      modalPromise = null;
      return null;
    });

    if (!resizeHandler) {
      resizeHandler = function() {
        syncCardChamfers();
        if (sceneInstance && dialogEl && dialogEl.open && !transitioning) {
          sceneInstance.setSize(window.innerWidth, window.innerHeight);
        }
        Object.keys(previewScenes).forEach(function(key) {
          var s = previewScenes[key];
          var c = document.getElementById(VARIANTS[key].canvasId);
          if (s && c && c.clientWidth && c.clientHeight) s.setSize(c.clientWidth, c.clientHeight);
        });
      };
      visibilityHandler = function() {
        if (sceneInstance && dialogEl && dialogEl.open) sceneInstance.setPaused(document.hidden);
        syncPreviewPause();
      };
      window.addEventListener("resize", resizeHandler);
      document.addEventListener("visibilitychange", visibilityHandler);
    }
    return modalPromise;
  }

  // ----------------------------------------------------- shared transition
  function getCardChamfer(cardEl, cRect) {
    if (!cardEl) return { x: 0, y: 0 };
    var cs = getComputedStyle(cardEl);
    var wVal = cs.getPropertyValue("--clip-path-width").trim();
    var hVal = cs.getPropertyValue("--clip-path-height").trim();
    var cx = 0;
    var cy = 0;
    if (wVal) {
      cx = wVal.endsWith("%")
        ? cRect.width * (1 - parseFloat(wVal) / 100)
        : cRect.width - parseFloat(wVal);
    }
    if (hVal) {
      cy = hVal.endsWith("%")
        ? cRect.height * (parseFloat(hVal) / 100)
        : parseFloat(hVal);
    }
    if (!isFinite(cx) || cx < 0) cx = 0;
    if (!isFinite(cy) || cy < 0) cy = 0;
    return { x: Math.min(cx, cRect.width), y: Math.min(cy, cRect.height) };
  }

  function rectVars(previewRect, cardRect, cardEl) {
    var vw = window.innerWidth || 1;
    var vh = window.innerHeight || 1;
    var cRect = (cardRect && cardRect.width && cardRect.height) ? cardRect : previewRect;
    var chamfer = getCardChamfer(cardEl, cRect);
    var L = cRect.left;
    var T = cRect.top;
    var R = cRect.right;
    var B = cRect.bottom;
    var s = Math.max(0.2, Math.min(1, previewRect.height / vh));
    return {
      clip: "polygon(" +
            L.toFixed(1) + "px " + T.toFixed(1) + "px, " +
            (R - chamfer.x).toFixed(1) + "px " + T.toFixed(1) + "px, " +
            R.toFixed(1) + "px " + (T + chamfer.y).toFixed(1) + "px, " +
            R.toFixed(1) + "px " + B.toFixed(1) + "px, " +
            L.toFixed(1) + "px " + B.toFixed(1) + "px)",
      fullClip: "polygon(0px 0px, " +
                vw.toFixed(1) + "px 0px, " +
                vw.toFixed(1) + "px 0px, " +
                vw.toFixed(1) + "px " + vh.toFixed(1) + "px, " +
                "0px " + vh.toFixed(1) + "px)",
      xform: "translate3d(" + ((previewRect.left + previewRect.width / 2) - vw / 2).toFixed(1) + "px," +
             ((previewRect.top + previewRect.height / 2) - vh / 2).toFixed(1) + "px,0) scale(" + s.toFixed(4) + ")"
    };
  }

  function cancelAnims() {
    if (revealTimer) { clearTimeout(revealTimer); revealTimer = null; }
    activeAnims.forEach(function(a) { try { a.cancel(); } catch (e) {} });
    activeAnims = [];
  }

  function playTransition(dlg, previewRect, cardRect, cardEl, opening, onDone) {
    var bg = dlg.querySelector(".conrad-dispenser-bg");
    var wrap = dlg.querySelector(".conrad-dispenser-canvas-wrap");
    var v = rectVars(previewRect, cardRect, cardEl);
    var fullXform = "translate3d(0px,0px,0) scale(1)";
    var opts = { duration: TRANSITION_MS, easing: TRANSITION_EASE, fill: "both" };

    cancelAnims();
    var bgFrames = opening
      ? [{ clipPath: v.clip, opacity: 0 }, { opacity: 1, offset: 0.32 }, { clipPath: v.fullClip, opacity: 1 }]
      : [{ clipPath: v.fullClip, opacity: 1 }, { opacity: 1, offset: 0.65 }, { clipPath: v.clip, opacity: 0 }];
    var a1 = bg.animate(bgFrames, opts);
    var a2 = wrap.animate(
      [{ transform: opening ? v.xform : fullXform }, { transform: opening ? fullXform : v.xform }], opts);
    activeAnims = [a1, a2];
    a2.finished.then(function() { onDone(); }, function() { /* cancelled */ });
  }

  function findCard(variantKey) {
    return document.querySelector('.ProductVariationsSlice .ProductVariationsCard[data-dispenser-variant="' + variantKey + '"]');
  }

  function openModal(variantKey) {
    var key = VARIANTS[variantKey] ? variantKey : "portable";
    if (transitioning || (dialogEl && dialogEl.open)) return;
    var cardEl = findCard(key) || document.querySelector(".ProductVariationsSlice .ProductVariationsCard");
    var previewWrap = cardEl ? cardEl.querySelector(".conrad-var-3d-preview") : null;
    if (!previewWrap) return;
    transitioning = true;
    activeVariant = key;

    warmModal().then(function(scene) {
      if (!scene || !engineMod) { transitioning = false; return; }
      var cfg = getEngineConfig(key, engineMod);
      return scene.setVariant(cfg.modelUrl, cfg.presets, cfg.defaultView, cfg.previewDist).then(function() {
        var dlg = dialogEl;
        syncCardChamfers();
        var previewRect = previewWrap.getBoundingClientRect();
        var cardRect = cardEl ? cardEl.getBoundingClientRect() : previewRect;
        var previewScene = previewScenes[key];
        var pose = previewScene ? previewScene.getPose() : null;

        populateModalVariant(key);
        scene.resetView();
        if (pose) scene.setPose(pose);
        scene.autoRotate = true;
        scene.setSize(window.innerWidth, window.innerHeight);

        document.querySelectorAll(".ProductVariationsSlice .ProductVariationsCard").forEach(function(c) {
          c.classList.toggle("is-modal-source", c === cardEl);
        });
        document.body.classList.add("modal-3d-open");
        if (window.Global && Global.lenis && typeof Global.lenis.stop === "function") Global.lenis.stop();

        dlg.classList.remove("is-expanded");
        dlg.showModal();
        scene.renderFrame();
        previewWrap.style.opacity = "0";
        syncPreviewPause();
        scene.setPaused(false);

        playTransition(dlg, previewRect, cardRect, cardEl, true, function() {
          cancelAnims();
          transitioning = false;
        });

        requestAnimationFrame(function() {
          requestAnimationFrame(function() { dlg.classList.add("is-expanded"); });
        });
      });
    }).catch(function(err) {
      console.error("[dispenser] Failed to open modal:", err);
      transitioning = false;
    });
  }

  function closeModal() {
    if (transitioning || !dialogEl || !dialogEl.open || !sceneInstance) return;
    var key = activeVariant;
    var cardEl = findCard(key) || document.querySelector(".ProductVariationsSlice .ProductVariationsCard");
    var previewWrap = cardEl ? cardEl.querySelector(".conrad-var-3d-preview") : null;
    if (!previewWrap) {
      dialogEl.close();
      return;
    }
    transitioning = true;
    var dlg = dialogEl;
    var scene = sceneInstance;
    syncCardChamfers();
    var previewRect = previewWrap.getBoundingClientRect();
    var cardRect = cardEl ? cardEl.getBoundingClientRect() : previewRect;
    var cfg = engineMod ? getEngineConfig(key, engineMod) : { previewDist: 1.04 };

    dlg.classList.remove("is-expanded");
    scene.returnToPreviewPose(cfg.previewDist, TRANSITION_MS);
    Object.keys(partButtons).forEach(function(id) { partButtons[id].classList.remove("active"); });

    playTransition(dlg, previewRect, cardRect, cardEl, false, function() {
      var previewScene = previewScenes[key];
      if (previewScene) {
        previewScene.setPose(scene.getPose());
        previewScene.renderFrame();
      }
      previewWrap.style.opacity = "1";
      dlg.close();
      cancelAnims();
      scene.setPaused(true);
      document.body.classList.remove("modal-3d-open");
      if (cardEl) cardEl.classList.remove("is-modal-source");
      if (window.Global && Global.lenis && typeof Global.lenis.start === "function") Global.lenis.start();
      transitioning = false;
      syncPreviewPause();
    });

    revealTimer = setTimeout(function() {
      revealTimer = null;
      document.body.classList.remove("modal-3d-open");
    }, Math.round(TRANSITION_MS * 0.62));
  }

  // ------------------------------------------------------------ card mount
  function applyCardSpecs(card, specs, isCloned) {
    var container = card.querySelector(".characteristicsContainer");
    if (!container) {
      if (!isCloned) return;
      container = el("ul", "characteristicsContainer");
      card.appendChild(container);
    }
    var keys = Object.keys(specs);
    var rows = container.querySelectorAll(".characteristic-container");
    if ((isCloned || rows.length > 0) && rows.length !== keys.length) {
      container.innerHTML = "";
      keys.forEach(function(k) {
        var row = el("div", "characteristic-container");
        row.appendChild(el("div", "label", k));
        row.appendChild(el("div", "value", specs[k]));
        container.appendChild(row);
      });
    } else if (rows.length > 0) {
      rows.forEach(function(row, idx) {
        if (idx >= keys.length) { row.remove(); return; }
        row.style.opacity = "";
        row.style.transform = "";
        var lbl = row.querySelector(".label");
        var val = row.querySelector(".value");
        var k = keys[idx];
        if (lbl && lbl.textContent !== k) lbl.textContent = k;
        if (val && specs[k] && val.textContent !== specs[k]) val.textContent = specs[k];
      });
    }
  }

  function ensureCardTitle(card, variantKey, previewWrap) {
    var data = getVariantData(variantKey);
    var titleEl = card.querySelector(".conrad-var-card-title");
    if (!titleEl) {
      titleEl = el("h3", "conrad-var-card-title", data.title);
      if (previewWrap && previewWrap.parentNode === card) {
        previewWrap.insertAdjacentElement("afterend", titleEl);
      } else {
        card.insertBefore(titleEl, card.querySelector(".characteristicsContainer") || null);
      }
    } else if (titleEl.textContent !== data.title) {
      titleEl.textContent = data.title;
    }
  }

  function ensureCardFooter(card) {
    if (card.querySelector(".conrad-var-card-footer")) return;
    var footer = el("div", "conrad-var-card-footer");
    footer.setAttribute("aria-hidden", "true");
    var label = el("span", null, "Inspect 3D Model");
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("width", "14");
    svg.setAttribute("height", "14");
    svg.setAttribute("viewBox", "0 0 14 14");
    svg.setAttribute("fill", "none");
    var path = document.createElementNS(ns, "path");
    path.setAttribute("d", "M3.5 10.5L10.5 3.5M10.5 3.5H4.5M10.5 3.5V9.5");
    path.setAttribute("stroke", "currentColor");
    path.setAttribute("stroke-width", "1.4");
    path.setAttribute("stroke-linecap", "square");
    svg.appendChild(path);
    footer.appendChild(label);
    footer.appendChild(svg);
    card.appendChild(footer);
  }

  function setupCardPreview(card, variantKey) {
    var v = VARIANTS[variantKey];
    card.setAttribute("data-dispenser-variant", variantKey);
    // Clear any InView-applied inline hide styles on original & cloned cards alike
    card.style.opacity = "";
    card.style.transform = "";
    card.style.visibility = "";
    card.style.willChange = "";

    var headerEl = card.querySelector(".card-header");
    if (headerEl) headerEl.remove();
    var ctaWrap = card.querySelector(".ctaWrapper");
    if (ctaWrap) ctaWrap.remove();

    applyCardSpecs(card, v.specs, variantKey !== "portable");

    // Make the entire card clickable (not just the top 3D preview box)
    if (!card._conradOpenBound) {
      card._conradOpenBound = true;
      card.addEventListener("pointerenter", warmModal);
      card.addEventListener("click", function(e) {
        if (e.target && e.target.closest("a")) return;
        openModal(card.getAttribute("data-dispenser-variant") || variantKey);
      });
    }

    var existingPreview = card.querySelector(".conrad-var-3d-preview");
    if (existingPreview) {
      ensureCardTitle(card, variantKey, existingPreview);
      ensureCardFooter(card);
      return;
    }

    var img = card.querySelector("img.ResponsiveImage");
    var wrap = el("div", "conrad-var-3d-preview");
    wrap.setAttribute("role", "button");
    wrap.setAttribute("tabindex", "0");
    wrap.setAttribute("aria-label", v.ariaLabel);
    wrap.setAttribute("data-dispenser-variant", variantKey);

    var canvas = el("canvas", "conrad-var-3d-canvas");
    canvas.id = v.canvasId;
    canvas.setAttribute("data-dispenser-variant", variantKey);
    wrap.appendChild(canvas);

    wrap.addEventListener("keydown", function(e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        openModal(variantKey);
      }
    });

    if (img && img.parentNode) {
      img.parentNode.replaceChild(wrap, img);
    } else {
      card.insertBefore(wrap, card.firstChild);
    }
    ensureCardTitle(card, variantKey, wrap);
    ensureCardFooter(card);
  }

  function mountPreviewScene(variantKey) {
    if (previewScenes[variantKey]) return;
    var v = VARIANTS[variantKey];
    ensurePreviewObserver();
    loadEngineModule().then(function(mod) {
      var c = document.getElementById(v.canvasId);
      if (!c || previewScenes[variantKey]) return;
      var cfg = getEngineConfig(variantKey, mod);
      var scene = new mod.DispenserScene(c, {
        preview: true,
        modelUrl: cfg.modelUrl,
        presets: cfg.presets,
        defaultView: cfg.defaultView,
        previewDist: cfg.previewDist
      });
      scene._inView = true;
      previewScenes[variantKey] = scene;
      if (previewObserver) previewObserver.observe(c);
      syncPreviewPause();
    }).catch(function(err) {
      Conrad.util.warn("[dispenser] Preview load failed for " + variantKey + ":", err);
    });
  }

  function ensureClonedCard(grid, portableCard, variantKey) {
    var card = findCard(variantKey);
    if (!card) {
      card = portableCard.cloneNode(true);
      card.classList.remove("is-modal-source");
      card.style.opacity = "";
      card.style.transform = "";
      card.style.visibility = "";
      var clonedPreview = card.querySelector(".conrad-var-3d-preview");
      if (clonedPreview) clonedPreview.remove();
      grid.appendChild(card);
    }
    setupCardPreview(card, variantKey);
    return card;
  }

  function mountVariationsPreview() {
    var rootPv = (window.Conrad && Conrad.getActivePageView) ? Conrad.getActivePageView() : document;
    var grid = rootPv.querySelector(".ProductVariationsSlice .grid-container");
    var portableCard = rootPv.querySelector(".ProductVariationsSlice .ProductVariationsCard");
    if (!portableCard || !grid) return;

    // Subtle editorial interaction hint line above the 3 cards
    if (!grid.querySelector(".conrad-var-grid-hint")) {
      var hint = el("p", "conrad-var-grid-hint", "Interactive 3D — select any unit to orbit & inspect components");
      grid.insertBefore(hint, grid.firstChild);
    }

    // 1. Setup left card (Portable Dispenser)
    setupCardPreview(portableCard, "portable");

    // 2. Clone & mount middle card (Mining Crawler + Rear Dosing Module)
    ensureClonedCard(grid, portableCard, "crawler");

    // 3. Clone & mount right card (Modular Ternary Reagent Cartridges)
    ensureClonedCard(grid, portableCard, "cartridges");

    syncCardChamfers();
    requestAnimationFrame(syncCardChamfers);

    // Stagger 3D preview initialization so route fade-in stays smooth
    var idle = window.requestIdleCallback || function(fn) { return setTimeout(fn, 60); };
    idle(function() {
      if (!document.getElementById(VARIANTS.portable.canvasId)) return;
      // Re-sync portable card specs & footer after late framework hydration
      var pCard = findCard("portable");
      if (pCard) {
        applyCardSpecs(pCard, VARIANTS.portable.specs, false);
        ensureCardFooter(pCard);
      }
      mountPreviewScene("portable");
      setTimeout(function() { mountPreviewScene("crawler"); }, 90);
      setTimeout(function() { mountPreviewScene("cartridges"); }, 180);
    }, { timeout: 250 });

    idle(function() { warmModal(); }, { timeout: 2500 });
  }

  function cleanupDispenser() {
    cancelAnims();
    transitioning = false;
    if (variationsObserver) { variationsObserver.disconnect(); variationsObserver = null; }
    if (previewObserver) { previewObserver.disconnect(); previewObserver = null; }
    Object.keys(previewScenes).forEach(function(key) {
      if (previewScenes[key]) previewScenes[key].dispose();
    });
    previewScenes = {};
    if (sceneInstance) { sceneInstance.dispose(); sceneInstance = null; }
    modalPromise = null;
    if (resizeHandler) { window.removeEventListener("resize", resizeHandler); resizeHandler = null; }
    if (visibilityHandler) { document.removeEventListener("visibilitychange", visibilityHandler); visibilityHandler = null; }
    if (dialogEl) {
      if (dialogEl.open) dialogEl.close();
      if (dialogEl.isConnected) dialogEl.remove();
      dialogEl = null;
    }
    ["crawler", "cartridges"].forEach(function(k) {
      var c = findCard(k);
      if (c && c.isConnected) c.remove();
    });
    document.body.classList.remove("modal-3d-open");
    hotspotButtons = {};
    partButtons = {};
  }

  function ensureDispenserSection(onTech) {
    if (!onTech) {
      cleanupDispenser();
      return;
    }
    if (window.Conrad && Conrad.claimPageView && !Conrad.claimPageView("/technology")) return;
    var legacySec = document.getElementById("conrad-dispenser-section");
    if (legacySec) legacySec.remove();

    mountVariationsPreview();
    if (!findCard("cartridges") && !variationsObserver && typeof MutationObserver !== "undefined") {
      variationsObserver = new MutationObserver(function() {
        if (document.querySelector(".ProductVariationsSlice .ProductVariationsCard")) {
          mountVariationsPreview();
          if (findCard("cartridges") && variationsObserver) {
            variationsObserver.disconnect();
            variationsObserver = null;
          }
        }
      });
      variationsObserver.observe(document.body, { childList: true, subtree: true });
    }
  }

  window.Conrad = window.Conrad || {};
  window.Conrad.ensureDispenserSection = ensureDispenserSection;
  window.Conrad.openDispenserModal = openModal;
})();
