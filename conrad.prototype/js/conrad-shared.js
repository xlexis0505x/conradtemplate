/**
 * Conrad Prototype — Shared Utilities & Global Namespace
 */

window.Conrad = window.Conrad || {};
Conrad.ASSET_VER = "20261221f";
Conrad.DEBUG = false;

// ── Shared Utilities ───────────────────────────────────────
var _escapeMap = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
Conrad.util = {
  escapeHTML: function(str) {
    if (str == null) return "";
    return String(str).replace(/[&<>"']/g, function(ch) { return _escapeMap[ch]; });
  },
  qualifyAssetUrl: function(url) {
    return (typeof window.qualifyAssetUrl === "function") ? window.qualifyAssetUrl(url) : url;
  },
  qualifyUrl: function(url) {
    return (typeof window.qualifyUrl === "function") ? window.qualifyUrl(url) : url;
  },
  warn: function() {
    if (Conrad.DEBUG && typeof console !== "undefined" && console.warn) {
      console.warn.apply(console, arguments);
    }
  }
};

// ── Environment & Accessibility Helpers ────────────────────
Conrad.env = {
  isCoarsePointer: function() {
    return !!(window.matchMedia && window.matchMedia("(pointer: coarse)").matches);
  },
  prefersReducedMotion: function() {
    return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  },
  maxPixelRatio: function(desktopCap, coarseCap) {
    var dCap = desktopCap || 2;
    var cCap = coarseCap || 1.5;
    return Math.min(window.devicePixelRatio || 1, this.isCoarsePointer() ? cCap : dCap);
  }
};

// ── Lifecycle Disposer (listeners, observers, timers) ──────
Conrad.createDisposer = function() {
  var controller = (typeof AbortController !== "undefined") ? new AbortController() : null;
  var cleanups = [];
  var disposed = false;
  return {
    listen: function(target, type, handler, opts) {
      if (!target || disposed) return;
      if (controller) {
        var o = (opts && typeof opts === "object") ? Object.assign({}, opts, { signal: controller.signal }) : { capture: !!opts, signal: controller.signal };
        target.addEventListener(type, handler, o);
      } else {
        target.addEventListener(type, handler, opts);
        cleanups.push(function() { target.removeEventListener(type, handler, opts); });
      }
    },
    observe: function(obs) {
      if (obs && typeof obs.disconnect === "function") {
        cleanups.push(function() { obs.disconnect(); });
      }
      return obs;
    },
    timeout: function(fn, ms) {
      var id = setTimeout(fn, ms);
      cleanups.push(function() { clearTimeout(id); });
      return id;
    },
    add: function(fn) {
      if (typeof fn === "function") cleanups.push(fn);
    },
    dispose: function() {
      if (disposed) return;
      disposed = true;
      if (controller) {
        try { controller.abort(); } catch (e) {}
      }
      for (var i = cleanups.length - 1; i >= 0; i--) {
        try { cleanups[i](); } catch (e) {}
      }
      cleanups = [];
    }
  };
};

// ── Shared UI Helpers ──────────────────────────────────────
Conrad.ui = {
  observeVisibility: function(el, onChange, options) {
    if (!el || typeof IntersectionObserver === "undefined") return null;
    var observer = new IntersectionObserver(function(entries) {
      var entry = entries[0];
      if (entry) onChange(!!entry.isIntersecting, entry);
    }, options || { threshold: 0.01 });
    observer.observe(el);
    return observer;
  },
  bindModal: function(opts) {
    var modal = opts && opts.modal;
    if (!modal) return { open: function() {}, close: function() {}, dispose: function() {} };
    var disposer = (opts && opts.disposer) || Conrad.createDisposer();
    var open = function() {
      modal.classList.add("open");
      modal.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      if (opts.onOpen) opts.onOpen();
    };
    var close = function() {
      modal.classList.remove("open");
      modal.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
      if (opts.onClose) opts.onClose();
    };
    if (opts.openBtn) disposer.listen(opts.openBtn, "click", open);
    if (opts.closeBtn) disposer.listen(opts.closeBtn, "click", close);
    if (opts.backdrop) disposer.listen(opts.backdrop, "click", close);
    disposer.listen(window, "keydown", function(e) {
      if (e.key === "Escape" && modal.classList.contains("open")) close();
    });
    return { open: open, close: close, dispose: function() { disposer.dispose(); } };
  }
};

// ── Shared 3D Engine Lazy-Loader ───────────────────────────
Conrad._enginePromises = {};
Conrad.loadEngine = function(path, version) {
  if (!Conrad._enginePromises[path]) {
    var ver = version || Conrad.ASSET_VER;
    var raw = path + (path.indexOf("?") === -1 ? "?v=" : "&v=") + ver;
    Conrad._enginePromises[path] = import(Conrad.util.qualifyAssetUrl(raw));
  }
  return Conrad._enginePromises[path];
};

// ── Base & Route Path Normalizer (fallback if index.html head script absent) ──
if (typeof window.getAppPath !== "function") {
  window.getAppPath = function(pathname) {
    var p = (pathname !== undefined ? pathname : window.location.pathname).split('?')[0].split('#')[0].replace(/\/$/, "") || "/";
    if (p === "/index.html") return "/";
    if (p.startsWith("/conradtemplate")) p = p.substring(15);
    if (p.startsWith("/cn")) p = p.substring(3);
    p = p.replace(/\/$/, "");
    if (!p.startsWith("/")) p = "/" + p;
    if (p === "/index.html" || p === "") return "/";
    return p;
  };
}

// ── Route helpers ──────────────────────────────────────────
Conrad.route = {
  current: function() {
    return window.getAppPath();
  },
  is: function(path) {
    return this.current() === path;
  },
  isHome: function() {
    return this.is("/");
  },
  isTech: function() {
    return this.is("/technology");
  },
  isBiz: function() {
    return this.is("/business");
  },
  isAbout: function() {
    return this.is("/about");
  }
};

// ── Active PageView Helper (avoids mounting into outgoing PageView) ──
Conrad.isTransitioning = function() {
  return document.querySelectorAll(".ViewController > .PageView").length > 1;
};

Conrad.getActivePageView = function() {
  var pvs = document.querySelectorAll(".ViewController > .PageView");
  if (pvs.length > 1) return pvs[pvs.length - 1];
  return pvs[0] || document;
};

Conrad.claimPageView = function(routeKey) {
  if (Conrad.isTransitioning()) return null;
  var pv = document.querySelector(".ViewController > .PageView");
  if (!pv) return document;
  if (pv.dataset.conradRoute && pv.dataset.conradRoute !== routeKey) {
    return null;
  }
  pv.dataset.conradRoute = routeKey;
  return pv;
};

// ── DOMReady helper ────────────────────────────────────────
Conrad.onReady = function(fn) {
  if (document.readyState === "complete" || document.readyState === "interactive") {
    fn();
  } else {
    document.addEventListener("DOMContentLoaded", fn);
  }
};

// ── Shared resize manager ──────────────────────────────────
Conrad.resize = {
  _callbacks: [],
  add: function(fn) {
    if (typeof fn === "function") {
      this._callbacks.push(fn);
    }
  },
  _fire: function() {
    for (var i = 0; i < this._callbacks.length; i++) {
      try {
        this._callbacks[i]();
      } catch (e) {
        console.error("[Conrad.resize] callback error:", e);
      }
    }
  },
  init: function() {
    var self = this;
    window.addEventListener("resize", function() {
      self._fire();
    });
  }
};

Conrad.resize.init();
