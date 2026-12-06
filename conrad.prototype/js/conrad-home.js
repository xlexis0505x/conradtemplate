/**
 * Conrad Prototype — Home Route Bento Grid Interactive Zoom Modal
 */

(function() {
  function escapeHTML(str) {
    if (str == null) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  var DEFAULT_SUB_DATA = [
    {
      title: "01 // Chitosan Binding",
      subtitle: "Charge Neutralisation (0–3 mg/L)",
      desc: "Chitosan binds negatively charged abyssal clay particles in 35 ppt seawater, clumping fine suspended silt together without synthetic acrylamide monomers.",
      image: "/assets/images/subsea/bento-01-flocculation.jpg"
    },
    {
      title: "02 // Plant-Starch Bridging",
      subtitle: "Floc Chain Support (0–120 mg/L)",
      desc: "Gelatinised plant starch links chitosan-bound particles into larger, tougher flocs so they do not break apart in bottom currents.",
      image: "/assets/images/subsea/bento-02-manifold.jpg"
    },
    {
      title: "03 // Bentonite Weighting",
      subtitle: "Mineral Ballasting (0–20% Mass)",
      desc: "Fine natural bentonite clay packs into the floc structure, adding weight to speed up settling and help the settled layer resist resuspension.",
      image: "/assets/images/subsea/bento-03-adcp.jpg"
    },
    {
      title: "04 // Crawler-Mounted Release",
      subtitle: "Treated Right at the Source",
      desc: "Released directly from existing mining crawlers into the discharge plume, so operators can treat disturbed sediment on site without rebuilding ships.",
      image: "/assets/images/subsea/bento-04-digital-twin.jpg"
    },
    {
      title: "05 // Built for G09 & ISA Rules",
      subtitle: "Practical Data for Environmental Permits",
      desc: "Tracks turbidity, suspended solids, and settling rates to support Cook Islands SBMA G09 management plans and International Seabed Authority (ISA) reviews.",
      image: "/assets/images/subsea/bento-05-telemetry.jpg"
    },
    {
      title: "06 // Works in 35 ppt Seawater",
      subtitle: "Tested Across 0–35 ppt Salinity",
      desc: "Many land-based synthetic flocculants lose performance in salty water. Our three-part mix is formulated for full-strength 35 ppt seawater across a 0, 10, 20, and 35 ppt sweep.",
      image: "/assets/images/subsea/bento-06-offshore-skid.jpg"
    },
    {
      title: "07 // Safer for Marine Life",
      subtitle: "Bio-Based Alternative to Synthetic PAM",
      desc: "Replaces petroleum-derived polyacrylamide (which carries toxic acrylamide monomer risks) with chitosan, plant starch, and natural clay to protect filter feeders and benthic habitats.",
      image: "/assets/images/subsea/bento-07-pressure-vessel.jpg"
    }
  ];

  function getSubData() {
    if (window.Conrad && Conrad.content) {
      var cards = Conrad.content.get("home.bentoCards");
      if (cards && cards.length) return cards;
    }
    return DEFAULT_SUB_DATA;
  }

  var activeCard = null;
  var isClosing = false;
  var isOpen = false;

  function ensureModalDOM() {
    var oldBackdrop = document.getElementById("conrad-inspection-backdrop");
    if (oldBackdrop) oldBackdrop.remove();
    var oldPanel = document.getElementById("conrad-inspection-panel");
    if (oldPanel) oldPanel.remove();

    document.querySelectorAll(".inspect-pill").forEach(function(p) { p.remove(); });

    if (document.getElementById("conrad-bento-modal")) return;

    var modal = document.createElement("div");
    modal.id = "conrad-bento-modal";
    modal.innerHTML = `
      <div class="bento-modal-backdrop"></div>
      <div class="bento-modal-container">
        <div class="bento-modal-media">
          <img id="bento-modal-img" src="" alt="Subsystem Expanded View">
          <div class="bento-modal-credit" id="bento-modal-credit"></div>
        </div>
        <div class="bento-modal-info">
          <h3 class="bento-modal-title" id="bento-modal-title"></h3>
          <div class="bento-modal-subtitle" id="bento-modal-subtitle"></div>
          <p class="bento-modal-desc" id="bento-modal-desc"></p>
        </div>
      </div>
    `;
    document.body.appendChild(modal);

    modal.addEventListener("click", function(e) {
      e.preventDefault();
      e.stopPropagation();
      zoomBack();
    });
  }

  function zoomOutwards(card, index) {
    if (isOpen || isClosing) return;
    ensureModalDOM();

    var data = getSubData()[index];
    if (!data) return;

    var modal = document.getElementById("conrad-bento-modal");
    var container = modal.querySelector(".bento-modal-container");
    var backdrop = modal.querySelector(".bento-modal-backdrop");
    var imgEl = document.getElementById("bento-modal-img");
    var titleEl = document.getElementById("bento-modal-title");
    var subEl = document.getElementById("bento-modal-subtitle");
    var descEl = document.getElementById("bento-modal-desc");

    var cardImg = card.querySelector("img");
    var imgSrc = (cardImg && (cardImg.currentSrc || cardImg.src)) || data.image;
    if (typeof window.qualifyUrl === "function" && imgSrc) {
      imgSrc = window.qualifyUrl(imgSrc);
    }

    var BENTO_CREDITS = [
      "Image: Wikimedia Commons (CC BY-SA 2.0)",
      "Image: Wikimedia Commons (CC BY 4.0)",
      "Image: Wikimedia Commons (CC BY-SA 3.0)",
      "Image: NOAA Photo Library (Public Domain)",
      "Image: NOAA Photo Library (Public Domain)",
      "Image: NOAA Ocean Explorer (Public Domain)",
      "Image: NOAA Ocean Explorer (Public Domain)"
    ];
    var creditEl = document.getElementById("bento-modal-credit");
    if (creditEl) {
      creditEl.textContent = data.credit || BENTO_CREDITS[index] || "";
    }

    imgEl.src = imgSrc;
    titleEl.textContent = data.title;
    subEl.textContent = data.subtitle;
    descEl.textContent = data.desc;

    activeCard = card;
    isOpen = true;

    var cardRect = card.getBoundingClientRect();

    modal.style.display = "flex";
    modal.classList.add("active");

    if (window.gsap) {
      gsap.killTweensOf([container, backdrop]);
      var finalRect = container.getBoundingClientRect();

      var scaleX = Math.max(0.2, cardRect.width / finalRect.width);
      var scaleY = Math.max(0.2, cardRect.height / finalRect.height);
      var deltaX = (cardRect.left + cardRect.width / 2) - (finalRect.left + finalRect.width / 2);
      var deltaY = (cardRect.top + cardRect.height / 2) - (finalRect.top + finalRect.height / 2);

      gsap.fromTo(backdrop, 
        { opacity: 0, backdropFilter: "blur(0px)", WebkitBackdropFilter: "blur(0px)" }, 
        { opacity: 1, backdropFilter: "blur(14px)", WebkitBackdropFilter: "blur(14px)", duration: 0.38, ease: "power2.out" }
      );

      gsap.fromTo(container,
        {
          x: deltaX,
          y: deltaY,
          scaleX: scaleX,
          scaleY: scaleY,
          opacity: 0.85,
          transformOrigin: "center center"
        },
        {
          x: 0,
          y: 0,
          scaleX: 1,
          scaleY: 1,
          opacity: 1,
          duration: 0.42,
          ease: "power3.out"
        }
      );
    }
  }

  function zoomBack() {
    if (!isOpen || isClosing) return;
    isClosing = true;

    var modal = document.getElementById("conrad-bento-modal");
    if (!modal) {
      isOpen = false;
      isClosing = false;
      return;
    }

    var container = modal.querySelector(".bento-modal-container");
    var backdrop = modal.querySelector(".bento-modal-backdrop");

    if (window.gsap && activeCard) {
      var currentCardRect = activeCard.getBoundingClientRect();
      var finalRect = container.getBoundingClientRect();

      var scaleX = Math.max(0.2, currentCardRect.width / finalRect.width);
      var scaleY = Math.max(0.2, currentCardRect.height / finalRect.height);
      var deltaX = (currentCardRect.left + currentCardRect.width / 2) - (finalRect.left + finalRect.width / 2);
      var deltaY = (currentCardRect.top + currentCardRect.height / 2) - (finalRect.top + finalRect.height / 2);

      gsap.killTweensOf([container, backdrop]);

      gsap.to(backdrop, {
        opacity: 0,
        backdropFilter: "blur(0px)",
        WebkitBackdropFilter: "blur(0px)",
        duration: 0.3,
        ease: "power2.inOut"
      });

      gsap.to(container, {
        x: deltaX,
        y: deltaY,
        scaleX: scaleX,
        scaleY: scaleY,
        opacity: 0,
        duration: 0.32,
        ease: "power2.inOut",
        onComplete: function() {
          modal.style.display = "none";
          modal.classList.remove("active");
          gsap.set(container, { clearProps: "all" });
          gsap.set(backdrop, { clearProps: "all" });
          isOpen = false;
          isClosing = false;
          activeCard = null;
        }
      });
    } else {
      modal.style.display = "none";
      modal.classList.remove("active");
      isOpen = false;
      isClosing = false;
      activeCard = null;
    }
  }

  var cachedDOM = {
    path: null,
    videoSlice: null,
    homeHero: null,
    cards: null,
    arsenalItems: null
  };

  function isNodeValid(nodeOrList, minLen) {
    if (!nodeOrList) return false;
    if (nodeOrList instanceof NodeList || Array.isArray(nodeOrList)) {
      var needed = minLen || 1;
      return nodeOrList.length >= needed && document.contains(nodeOrList[0]) && document.contains(nodeOrList[nodeOrList.length - 1]);
    }
    return document.contains(nodeOrList);
  }

  function updateHomeContent() {
    var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    var onHome = (p === "" || p === "/" || p === "/index.html");

    if (cachedDOM.path !== p) {
      cachedDOM.path = p;
      cachedDOM.videoSlice = null;
      cachedDOM.homeHero = null;
      cachedDOM.cards = null;
      cachedDOM.arsenalItems = null;
    }

    if (!onHome) {
      var stats = document.getElementById("conrad-company-stats");
      if (stats) stats.remove();
      return;
    }

    // 1. Mount Stats Section right below FeaturedAnnouncementSlice or HomeHero
    if (!isNodeValid(cachedDOM.videoSlice)) cachedDOM.videoSlice = document.querySelector(".FeaturedAnnouncementSlice");
    if (!isNodeValid(cachedDOM.homeHero)) cachedDOM.homeHero = document.querySelector(".HomeHero");

    var videoSlice = cachedDOM.videoSlice;
    var homeHero = cachedDOM.homeHero;
    var anchor = videoSlice || homeHero;
    var statsEl = document.getElementById("conrad-company-stats");

    if (anchor) {
      if (!statsEl) {
        var sec = document.createElement("section");
        sec.id = "conrad-company-stats";
        sec.className = "conrad-stats-section";
        sec.style.cssText = "padding-bottom: 0; border-bottom: none;";
        sec.innerHTML = `
          <div class="conrad-stats-inner">
            <div class="conrad-stats-header" style="margin-bottom: 0;">
              <div class="conrad-kicker">01 // THE PROBLEM &amp; VALIDATION BASELINE</div>
              <h2 class="conrad-section-title">Net Zero Without Costing Our Oceans</h2>
              <p class="conrad-section-lead">Mineral demand grows 10%/yr while plumes cut seafloor fauna 37% — driving our chitosan, starch, and bentonite treatment.</p>
            </div>
          </div>
        `;
        anchor.parentNode.insertBefore(sec, anchor.nextSibling);
        statsEl = sec;
        if (window.Global && Global.lenis) Global.lenis.resize();
      } else if (statsEl.previousElementSibling !== anchor) {
        anchor.parentNode.insertBefore(statsEl, anchor.nextSibling);
      }

      // Move .ArsenalSlice (4 visual stat cards) directly under the stats header
      var arsenalSlice = document.querySelector(".ArsenalSlice");
      if (arsenalSlice && statsEl && arsenalSlice.previousElementSibling !== statsEl) {
        statsEl.parentNode.insertBefore(arsenalSlice, statsEl.nextSibling);
        if (window.Global && Global.lenis) Global.lenis.resize();
      }
    }

    // 2. Update FeaturedAnnouncementSlice title & subtitle
    if (videoSlice) {
      var title = videoSlice.querySelector("h2, .title");
      if (title && !title.dataset.customized) {
        title.dataset.customized = "true";
        title.innerText = "Autonomous Plume Mitigation System";
      }
      var desc = videoSlice.querySelector(".description, p");
      if (desc && !desc.dataset.customized) {
        desc.dataset.customized = "true";
        desc.innerText = "Crawler-Released Chitosan, Plant Starch & Bentonite Bio-Flocculation";
      }
    }

    // 3. Update 7 Bento Cards text on Home
    var subData = getSubData();
    if (!isNodeValid(cachedDOM.cards, subData.length)) cachedDOM.cards = document.querySelectorAll(".FeaturedProductsCard");
    var cards = cachedDOM.cards;
    cards.forEach(function(card, idx) {
      if (idx < subData.length) {
        var data = subData[idx];
        var titleEl = card.querySelector("h2.title, .title");
        var descEl = card.querySelector("h4.description, .description");
        var descHidden = card.querySelector("h4.descriptionHidden, .descriptionHidden");
        if (titleEl && titleEl.innerText !== data.title) {
          titleEl.innerText = data.title;
        }
        if (descEl && descEl.innerText !== data.subtitle) {
          descEl.innerText = data.subtitle;
        }
        if (descHidden && descHidden.innerText !== data.subtitle) {
          descHidden.innerText = data.subtitle;
        }
        var imgEl = card.querySelector("img");
        if (imgEl && data.image) {
          var targetImg = (typeof window.qualifyUrl === "function") ? window.qualifyUrl(data.image) : data.image;
          card.querySelectorAll("picture source").forEach(function(srcEl) { srcEl.remove(); });
          if (!imgEl.src || !imgEl.src.includes(data.image) || imgEl.hasAttribute("srcset")) {
            imgEl.removeAttribute("srcset");
            imgEl.removeAttribute("data-src");
            imgEl.removeAttribute("data-srcset");
            imgEl.src = targetImg;
          }
          if (!imgEl.dataset.conradImgLocked) {
            imgEl.dataset.conradImgLocked = targetImg;
            new MutationObserver(function() {
              var locked = imgEl.dataset.conradImgLocked;
              if (imgEl.hasAttribute("srcset")) imgEl.removeAttribute("srcset");
              if (locked && !imgEl.src.includes(data.image)) {
                imgEl.src = locked;
              }
            }).observe(imgEl, { attributes: true, attributeFilter: ["src", "srcset"] });
          }
        }
      }
    });

    // 4. Update 4 ArsenalSlice metric cards images on Home
    if (!isNodeValid(cachedDOM.arsenalItems, 4)) cachedDOM.arsenalItems = document.querySelectorAll(".ArsenalSlice .ArsenalItem");
    var arsenalItems = cachedDOM.arsenalItems;
    var M = (window.Conrad && window.Conrad.MEDIA) || {};
    var arsenalImages = [
      M.arsenalMinerals || "/assets/images/subsea/arsenal-01-minerals.jpg",
      M.arsenalFauna || "/assets/images/subsea/arsenal-02-fauna.jpg",
      M.arsenalCrawler || "/assets/images/subsea/arsenal-03-crawler.jpg",
      M.arsenalFlocculation || "/assets/images/subsea/arsenal-04-flocculation.jpg"
    ];
    var arsenalSources = [
      "https://www.iea.org/reports/global-critical-minerals-outlook-2026/market-overview#abstract",
      "https://www.nature.com/articles/s41559-025-02911-4",
      "https://isa.org.jm/exploration-contracts/",
      null
    ];
    var arsenalLabels = [
      "Critical Mineral Demand",
      "Seabed Fauna Loss",
      "Global Seabed Contracts",
      "Chitosan · Starch · Clay"
    ];
    var arsenalCredits = [
      "Image: Tetra Tech",
      "Image: Twinkl",
      "Image: Stimson Center",
      "Image: Smalted"
    ];
    arsenalItems.forEach(function(item, idx) {
      if (idx < arsenalImages.length) {
        var img = item.querySelector("img");
        if (img && (!img.src || !img.src.includes(arsenalImages[idx]))) {
          img.src = arsenalImages[idx];
          img.removeAttribute("srcset");
        }
      }
      var sub = item.querySelector(".subtitle");
      if (sub && arsenalLabels[idx] && sub.innerText !== arsenalLabels[idx]) {
        sub.innerText = arsenalLabels[idx];
      }
      var bottom = item.querySelector(".bottom");
      if (bottom && arsenalCredits[idx] && !bottom.querySelector(".arsenal-credit")) {
        var creditEl = document.createElement("div");
        creditEl.className = "arsenal-credit";
        creditEl.textContent = arsenalCredits[idx];
        bottom.appendChild(creditEl);
      }
      var srcUrl = arsenalSources[idx];
      if (srcUrl && !item.dataset.sourceBound) {
        item.dataset.sourceBound = "true";
        item.style.cursor = "pointer";
        var linkEl = item.tagName === "A" ? item : item.querySelector("a");
        if (linkEl) {
          linkEl.setAttribute("href", srcUrl);
          linkEl.setAttribute("target", "_blank");
          linkEl.setAttribute("rel", "noopener noreferrer");
        }
        item.addEventListener("click", function(e) {
          e.preventDefault();
          e.stopPropagation();
          e.stopImmediatePropagation();
          window.open(srcUrl, "_blank", "noopener,noreferrer");
        }, true);
      }
    });
  }

  function attachCardListeners() {
    var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    if (p !== "" && p !== "/" && p !== "/index.html") return;
    if (window.__dismissPrepaint) window.__dismissPrepaint();
    ensureModalDOM();
    updateHomeContent();

    var subDataLen = getSubData().length;
    if (!isNodeValid(cachedDOM.cards, subDataLen)) cachedDOM.cards = document.querySelectorAll(".FeaturedProductsCard");
    var cards = cachedDOM.cards;
    cards.forEach(function(card, idx) {
      var pill = card.querySelector(".inspect-pill");
      if (pill) pill.remove();

      if (!card.dataset.bentoZoomBound) {
        card.dataset.bentoZoomBound = "true";
        card.dataset.bentoIndex = idx;

        card.addEventListener("click", function(e) {
          e.preventDefault();
          e.stopPropagation();

          if (isClosing) return;
          var index = parseInt(card.dataset.bentoIndex, 10);
          if (isOpen && activeCard === card) {
            zoomBack();
          } else {
            zoomOutwards(card, index);
          }
        }, true);
      }
    });
  }

  document.addEventListener("keydown", function(e) {
    if (e.key === "Escape" || e.keyCode === 27) {
      zoomBack();
    }
  });

  setInterval(attachCardListeners, 250);

  if (window.Conrad && Conrad.onReady) {
    Conrad.onReady(attachCardListeners);
  } else if (document.readyState === "complete" || document.readyState === "interactive") {
    attachCardListeners();
  } else {
    window.addEventListener("DOMContentLoaded", attachCardListeners);
    window.addEventListener("load", attachCardListeners);
  }
})();
