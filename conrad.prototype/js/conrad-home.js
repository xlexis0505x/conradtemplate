/**
 * Conrad Prototype — Home Route Bento Grid Interactive Zoom Modal
 */

(function() {
  var escapeHTML = Conrad.util.escapeHTML;

  var DEFAULT_SUB_DATA = [
    {
      title: "01 // Chitosan Charge Binding",
      subtitle: "Bio-Based Coagulant Aid",
      desc: "Bio-based coagulant aid initiates charge neutralisation on negatively charged kaolin clay in 35‰ seawater, starting micro-floc formation while lowering required PAC and PAM doses.",
      image: "/assets/images/subsea/lab-reagent-bottles.jpg?v=20261222s"
    },
    {
      title: "02 // PAC Coagulation",
      subtitle: "Inorganic Coagulant",
      desc: "Polyaluminum chloride aggressively neutralises remaining clay surface charges to destabilise the suspension and accelerate dense micro-clump formation.",
      image: "/assets/images/subsea/lab-pac-stirrer.jpg?v=20261222s"
    },
    {
      title: "03 // Anionic PAM Bridging",
      subtitle: "Long-Chain Polymeric Flocculant",
      desc: "Long-chain anionic polyacrylamide bridges micro-clumps into dense 100–500 μm macro-flocs — achieving 93.2% turbidity removal (620 → 42 NTU) in 5 minutes.",
      image: "/assets/images/subsea/lab-flocs-beakers.jpg?v=20261222m"
    },
    {
      title: "04 // Mineral Solidification",
      subtitle: "Proprietary Mineral Blend",
      desc: "A thermally activated calcined-kaolin mineral blend with alkaline activators stabilises flocculated sediment and maintains seabed deposit integrity.",
      image: "/assets/images/subsea/lab-settled-topdown.jpg?v=20261222m"
    },
    {
      title: "05 // Built for G09 & ISA Rules",
      subtitle: "Verified Bench Metrics",
      desc: "Logged 9.0 → 3.4 cm interface drop (5.6 cm in 5 min) and 42 NTU supernatant clarity to support Cook Islands SBMA G09, ISA EIA, and UN SDG 14 reviews.",
      image: "/assets/images/subsea/bento-05-telemetry.jpg"
    },
    {
      title: "06 // Works in 35‰ Seawater",
      subtitle: "pH 8.0 ± 0.2 · Sequential Order",
      desc: "Sequential ordered dosing (chitosan → PAC → PAM at 300 rpm) creates denser, more shear-resistant flocs than 2-minute interval dosing in full-strength 35‰ seawater.",
      image: "/assets/images/subsea/bento-06-offshore-skid.jpg"
    },
    {
      title: "07 // Low-Dose & Cost-Ready",
      subtitle: "US$0.24–0.73 / m³ Reagents",
      desc: "Balanced low dosages avoid PAC yellowing and excess PAM viscosity seen at elevated doses, keeping reagent cost between US$0.24–0.73 / m³, and total cost of approximately US$1.20/m³ when accounting for energy and labour costs.",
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
    if (imgSrc) {
      imgSrc = Conrad.util.qualifyUrl(imgSrc);
    }

    var BENTO_CREDITS = [
      "",
      "",
      "",
      "",
      "Image: NOAA Photo Library (Public Domain)",
      "Image: NOAA Ocean Explorer (Public Domain)",
      "Image: NOAA Ocean Explorer (Public Domain)"
    ];
    var creditEl = document.getElementById("bento-modal-credit");
    if (creditEl) {
      var creditText = data.credit || BENTO_CREDITS[index] || "";
      creditEl.textContent = creditText;
      creditEl.style.display = creditText ? "" : "none";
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
              <p class="conrad-section-lead">Validated chitosan, PAC, and anionic PAM dosing achieves 93.2% turbidity removal (620 → 42 NTU) in 5 minutes at US$0.24–0.73/m³ reagent cost.</p>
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
        desc.innerText = "Crawler-Released Chitosan, PAC & Anionic PAM + 20% Mineral Solidifier";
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
          var targetImg = Conrad.util.qualifyUrl(data.image);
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
      M.arsenalFlocculation || "/assets/images/subsea/lab-before-after-1370.jpg?v=20261222m"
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
      "Chitosan · PAC · Anionic PAM"
    ];
    var arsenalCredits = [
      "Image: Tetra Tech",
      "Image: Twinkl",
      "Image: Stimson Center",
      ""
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

    // 5. Update bottom MediaLinkSlice (China edition: BiliBili link, Innovation Video label & inline player)
    updateMediaLinkSlice();
  }

  function updateMediaLinkSlice() {
    var slice = document.querySelector(".MediaLinkSlice");
    if (!slice) return;
    var card = slice.querySelector(".MediaLinkCard");
    if (!card) return;

    var isChina = !!(window.Conrad && window.Conrad.isChina);
    var BILIBILI_URL = "https://b23.tv/L77Rb2R";
    var BILIBILI_EMBED = "https://player.bilibili.com/player.html?bvid=BV1ysUQzoE85&page=1&high_quality=1&danmaku=0&autoplay=0";

    // Top CTA link ("Watch on YouTube" -> "Watch on BiliBili")
    var ctaLink = card.querySelector(".topWrapper a.LinkButton, .topWrapper a");
    if (ctaLink) {
      var ctaTextEl = ctaLink.querySelector("p") || ctaLink;
      if (!ctaLink.dataset.origText) {
        ctaLink.dataset.origText = ctaTextEl.textContent || "Watch on YouTube";
        ctaLink.dataset.origHref = ctaLink.getAttribute("href") || "#";
        ctaLink.dataset.origAria = ctaLink.getAttribute("aria-label") || "";
      }

      if (isChina) {
        if (ctaTextEl.textContent !== "Watch on BiliBili") {
          ctaTextEl.textContent = "Watch on BiliBili";
        }
        if (ctaLink.getAttribute("href") !== BILIBILI_URL) {
          ctaLink.setAttribute("href", BILIBILI_URL);
        }
        ctaLink.setAttribute("target", "_blank");
        ctaLink.setAttribute("rel", "noopener noreferrer");
        ctaLink.setAttribute("aria-label", "Watch Innovation Video on BiliBili");
        if (!ctaLink.dataset.bilibiliBound) {
          ctaLink.dataset.bilibiliBound = "true";
          ctaLink.addEventListener("click", function(e) {
            if (window.Conrad && window.Conrad.isChina) {
              e.preventDefault();
              e.stopPropagation();
              e.stopImmediatePropagation();
              window.open(BILIBILI_URL, "_blank", "noopener,noreferrer");
            }
          }, true);
        }
      } else {
        if (ctaTextEl.textContent !== ctaLink.dataset.origText) {
          ctaTextEl.textContent = ctaLink.dataset.origText;
        }
        if (ctaLink.getAttribute("href") !== ctaLink.dataset.origHref) {
          ctaLink.setAttribute("href", ctaLink.dataset.origHref);
        }
        ctaLink.removeAttribute("target");
        ctaLink.removeAttribute("rel");
        if (ctaLink.dataset.origAria) {
          ctaLink.setAttribute("aria-label", ctaLink.dataset.origAria);
        }
      }
    }

    // Bottom label ("PROMO FILM // 01" -> "INNOVATION VIDEO // 01") & inline video view box
    var bottomWrapper = card.querySelector(".bottomWrapper");
    if (!bottomWrapper) return;

    var labelEl = bottomWrapper.querySelector(".label");
    if (labelEl) {
      if (!labelEl.dataset.origText) {
        labelEl.dataset.origText = labelEl.textContent || "PROMO FILM // 01";
      }
      var targetLabel = isChina ? "INNOVATION VIDEO // 01" : labelEl.dataset.origText;
      if (labelEl.textContent !== targetLabel) {
        labelEl.textContent = targetLabel;
      }
    }

    var previewImg = bottomWrapper.querySelector(".ResponsiveImage");
    var existingBox = bottomWrapper.querySelector(".conrad-bilibili-box");

    if (isChina) {
      bottomWrapper.classList.add("has-bilibili-player");
      if (previewImg) {
        previewImg.style.display = "none";
      }
      if (!existingBox) {
        var box = document.createElement("div");
        box.className = "conrad-bilibili-box";

        var iframe = document.createElement("iframe");
        iframe.className = "conrad-bilibili-iframe";
        iframe.src = BILIBILI_EMBED;
        iframe.title = "POSEIDON Innovation Video";
        iframe.loading = "lazy";
        iframe.setAttribute("scrolling", "no");
        iframe.setAttribute("frameborder", "0");
        iframe.setAttribute("referrerpolicy", "no-referrer");
        iframe.setAttribute("sandbox", "allow-scripts allow-same-origin allow-presentation");
        iframe.setAttribute("allow", "fullscreen; accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture");
        iframe.setAttribute("allowfullscreen", "true");

        box.appendChild(iframe);
        bottomWrapper.appendChild(box);
      }
    } else {
      bottomWrapper.classList.remove("has-bilibili-player");
      if (existingBox) {
        existingBox.remove();
      }
      if (previewImg) {
        previewImg.style.display = "";
      }
    }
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
