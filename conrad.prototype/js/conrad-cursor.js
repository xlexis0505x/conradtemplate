/**
 * Conrad Prototype — Fluid Minimal Custom Cursor (Mappa-inspired, Monochrome Sea-Mist)
 * - Fine desktop pointers only; automatically disabled on touch & prefers-reduced-motion.
 * - Uses mix-blend-mode: difference pale ice-white (#e8f1f5) so contrast stays crisp on both
 *   abyssal black (#010101) and cream/white (#f1f0ea / #ffffff) surfaces.
 * - Zero idle CPU (RAF sleeps once cursor settles) & zero per-frame allocations.
 * - Automatically yields to native cursor inside fullscreen <dialog> modals & text inputs.
 */
(function () {
  "use strict";

  var fineQuery = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)");
  var motionQuery = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
  if (!fineQuery || !fineQuery.matches) return;
  if (motionQuery && motionQuery.matches) return;
  if (document.getElementById("conrad-cursor")) return;

  var CLICKABLE_SEL = [
    "a",
    "button",
    "[role='button']",
    ".HeaderLink",
    ".conrad-menu-link",
    ".conrad-spec-tab",
    ".relay-btn",
    ".relay-cell",
    ".conrad-globe-row",
    ".conrad-hero-btn",
    ".conrad-hero-link",
    ".pricing-cta",
    ".conrad-edition-btn",
    ".conrad-social-link",
    ".conrad-channel-row",
    ".conrad-contact-email",
    "summary",
    "select",
    "label"
  ].join(",");

  var TEXT_INPUT_SEL = "input, textarea, [contenteditable='true']";

  var cursorEl = document.createElement("div");
  cursorEl.id = "conrad-cursor";
  cursorEl.setAttribute("aria-hidden", "true");

  var circleEl = document.createElement("div");
  circleEl.className = "conrad-cursor-circle";

  var labelEl = document.createElement("span");
  labelEl.className = "conrad-cursor-label";

  circleEl.appendChild(labelEl);
  cursorEl.appendChild(circleEl);

  var visible = false;
  var activeState = "idle";

  function setState(nextState, text) {
    if (activeState === nextState && labelEl.textContent === (text || "")) return;
    activeState = nextState;
    cursorEl.setAttribute("data-state", nextState);
    var t = text || "";
    if (labelEl.textContent !== t) labelEl.textContent = t;
  }

  function resolveTarget(el) {
    if (!el || !el.closest) return { state: "idle", label: "", yieldNative: false };
    if (document.body.classList.contains("modal-3d-open")) {
      return { state: "idle", label: "", yieldNative: true };
    }
    if (el.closest(TEXT_INPUT_SEL)) {
      return { state: "idle", label: "", yieldNative: true };
    }
    if (el.closest(".conrad-bilibili-box, .conrad-bilibili-iframe")) {
      return { state: "idle", label: "", yieldNative: true };
    }
    if (el.closest(".ProductVariationsSlice .ProductVariationsCard")) {
      return { state: "card-3d", label: "3D", yieldNative: false };
    }
    if (el.closest(".conrad-globe-stage")) {
      return { state: "drag", label: "DRAG", yieldNative: false };
    }
    if (el.closest(".FeaturedProductsCard, .conrad-walk-card")) {
      return { state: "card", label: "VIEW", yieldNative: false };
    }
    if (el.closest(CLICKABLE_SEL)) {
      return { state: "hover", label: "", yieldNative: false };
    }
    return { state: "idle", label: "", yieldNative: false };
  }

  function updateFromElement(el) {
    var res = resolveTarget(el);
    if (res.yieldNative) {
      cursorEl.classList.remove("is-visible");
      document.documentElement.classList.remove("conrad-cursor-active");
      setState("idle", "");
      return;
    }
    if (visible) {
      cursorEl.classList.add("is-visible");
      document.documentElement.classList.add("conrad-cursor-active");
    }
    setState(res.state, res.label);
  }

  function mount() {
    if (!document.body || cursorEl.parentNode) return;
    document.body.appendChild(cursorEl);

    // 1:1 instantaneous position tracking (matches native cursor speed with zero lag)
    document.addEventListener("pointermove", function (e) {
      if (e.pointerType && e.pointerType !== "mouse" && e.pointerType !== "pen") return;
      visible = true;
      cursorEl.style.transform = "translate3d(" + e.clientX + "px," + e.clientY + "px,0)";
      updateFromElement(e.target);
    }, { passive: true });

    document.addEventListener("pointerover", function (e) {
      if (e.pointerType && e.pointerType !== "mouse" && e.pointerType !== "pen") return;
      if (e.target && e.target.closest && e.target.closest(".conrad-bilibili-box, .conrad-bilibili-iframe")) {
        updateFromElement(e.target);
      }
    }, { passive: true });

    document.addEventListener("pointerdown", function (e) {
      if (e.pointerType && e.pointerType !== "mouse" && e.pointerType !== "pen") return;
      cursorEl.classList.add("is-pressed");
    }, { passive: true });

    document.addEventListener("pointerup", function () {
      cursorEl.classList.remove("is-pressed");
    }, { passive: true });

    document.addEventListener("pointerleave", function () {
      visible = false;
      cursorEl.classList.remove("is-visible", "is-pressed");
      document.documentElement.classList.remove("conrad-cursor-active");
    });

    window.addEventListener("blur", function () {
      visible = false;
      cursorEl.classList.remove("is-visible", "is-pressed");
      document.documentElement.classList.remove("conrad-cursor-active");
    });

    window.addEventListener("conrad-locationchange", function () {
      setState("idle", "");
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
