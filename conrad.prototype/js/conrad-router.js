/**
 * Conrad Prototype — Central SPA Route Coordinator
 * Synchronizes route changes, mounts/unmounts custom sections, and handles header state.
 */

(function() {
  var lastObservedPath = null;
  var isRouteSyncing = false;
  var navHydrated = false;

  // Element caches to prevent repeated expensive DOM queries
  var ROUTE_SPECS = [
    {
      match: function(p) { return p === "" || p === "/" || p === "/index.html"; },
      id: "bio-relay-track",
      fn: "ensureBioRelaySection",
      el: null
    },
    {
      match: function(p) { return p === "/technology" || p.startsWith("/technology/"); },
      id: "conrad-tech-spec-matrix",
      fn: "ensureTechSections",
      el: null
    },
    {
      match: function(p) { return p === "/business" || p.startsWith("/business/"); },
      id: "conrad-biz-doctrine",
      fn: "ensureBizTrack",
      el: null
    },
    {
      match: function(p) { return p === "/about" || p.startsWith("/about/"); },
      id: "conrad-walkalone-track",
      fn: "ensureAboutTrack",
      el: null
    }
  ];

  function syncAllRoutes() {
    if (isRouteSyncing) return;
    isRouteSyncing = true;
    try {
      var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
      if (p === "/index.html") p = "/";
      var routeChanged = (p !== lastObservedPath);
      if (routeChanged) {
        lastObservedPath = p;
        navHydrated = false;
      }
      if (routeChanged || !navHydrated) {
        updateNav(p);
      }

      for (var i = 0; i < ROUTE_SPECS.length; i++) {
        var spec = ROUTE_SPECS[i];
        var el = (spec.el && spec.el.isConnected) ? spec.el : (spec.el = document.getElementById(spec.id));
        var ensureFn = (window.Conrad && window.Conrad[spec.fn]) || window[spec.fn];
        if (typeof ensureFn !== "function") continue;
        var active = spec.match(p);
        if ((active && !el) || (!active && el)) {
          ensureFn();
        }
      }
    } finally {
      isRouteSyncing = false;
    }
  }

  function updateNav(p) {
    p = p || (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    if (p === "/index.html") p = "/";
    var links = document.querySelectorAll(".center-wrapper .HeaderLink");
    if (!links || links.length === 0) return false;
    var foundActive = false;
    links.forEach(function(l) {
      var rawHref = l.getAttribute("href") || "";
      var href = (window.getAppPath ? window.getAppPath(rawHref) : rawHref.replace(/\/$/, "")) || "/";
      if (href === "/index.html") href = "/";
      var isCurrent = false;
      if (href === "/") {
        isCurrent = (p === "" || p === "/");
      } else {
        isCurrent = (p === href || p.startsWith(href + "/"));
      }
      if (isCurrent) {
        l.classList.add("active");
        foundActive = true;
      } else {
        l.classList.remove("active");
      }
    });
    if (foundActive) {
      navHydrated = true;
    }
    return foundActive;
  }

  // 3D Modal state watcher for smooth header slide
  function sync3DModal() {
    var dialogs = document.querySelectorAll('.Product3DSlice dialog, #conrad-dispenser-dialog');
    var isOpen = false;
    for (var i = 0; i < dialogs.length; i++) {
      if (dialogs[i].open || dialogs[i].hasAttribute('open')) {
        isOpen = true;
        break;
      }
    }
    if (document.body.classList.contains('modal-3d-open') !== isOpen) {
      document.body.classList.toggle('modal-3d-open', isOpen);
    }
  }
  setInterval(sync3DModal, 50);

  window.syncAllRoutes = syncAllRoutes;
  if (window.Conrad) window.Conrad.syncAllRoutes = syncAllRoutes;

  window.addEventListener("conrad-locationchange", syncAllRoutes);
  window.addEventListener("popstate", syncAllRoutes);
  setInterval(syncAllRoutes, 100);

  if (window.Conrad && Conrad.onReady) {
    Conrad.onReady(syncAllRoutes);
  } else {
    document.addEventListener("DOMContentLoaded", syncAllRoutes);
  }
})();
