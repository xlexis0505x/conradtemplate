/**
 * Conrad Prototype — Technology Route Specifications Matrix & Comparison Table
 * Deep-sea marine engineering specs, 6,000m pressure tolerance, ADCP telemetry.
 */

(function() {
  const charsToReplace = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    "'": '&#39;',
    '"': '&quot;'
  };

  function escapeHTML(str) {
    if (str == null) return '';
    return String(str).replace(/[&<>'"]/g, function(tag) {
      return charsToReplace[tag] || tag;
    });
  }

  function getTechData() {
    var globalTech = (window.Conrad && Conrad.CONTENT_GLOBAL && Conrad.CONTENT_GLOBAL.tech) || {};
    var tech = (window.Conrad && Conrad.content && Conrad.content.get("tech")) || {};

    return {
      kicker: tech.kicker || globalTech.kicker || "02 // INDUSTRIAL SPECIFICATIONS",
      title: tech.title || globalTech.title || "Subsea Technical Envelope & Tolerances",
      lead: tech.lead || globalTech.lead || "High-density physical metrics, 600-bar hydrostatic pressure ratings, and acoustic telemetry built to marine engineering standards with commercial agile deployment.",
      tabs: (tech.tabs && tech.tabs.length) ? tech.tabs : (globalTech.tabs || [
        { filter: "all", label: "ALL" },
        { filter: "chassis", label: "CHASSIS & SLED" },
        { filter: "dosing", label: "DISPENSER MANIFOLD" },
        { filter: "sensing", label: "ACOUSTIC SENSORS" },
        { filter: "materials", label: "MATERIALS & PRESSURE" },
        { filter: "interfaces", label: "SUBSEA INTERFACES" }
      ]),
      schematics: (tech.schematics && tech.schematics.length) ? tech.schematics : (globalTech.schematics || []),
      specs: (tech.specs && tech.specs.length) ? tech.specs : (globalTech.specs || []),
      comparison: tech.comparison || globalTech.comparison || {}
    };
  }

  function generateTechHTML() {
    var data = getTechData();
    var brand = (window.Conrad && Conrad.content && Conrad.content.get("brandName")) || "DRUNKEAST";
    var comp = data.comparison || {};
    var compHeaders = {
      metric: (comp.headers && comp.headers.metric) || "PERFORMANCE DIMENSION",
      conrad: brand + " BIO-FLOCCULANT",
      legacy: (comp.headers && comp.headers.legacy) || "SYNTHETIC FLOCCULANTS / PASSIVE MONITORING"
    };
    var compRows = comp.rows || [];

    var specMatrixHTML = `
    <section id="conrad-tech-spec-matrix" class="conrad-spec-section">
      <div class="conrad-spec-inner">
        <div class="conrad-spec-header">
          <div class="conrad-kicker">${escapeHTML(data.kicker)}</div>
          <h2 class="conrad-section-title">${escapeHTML(data.title)}</h2>
          <p class="conrad-section-lead">${escapeHTML(data.lead)}</p>
        </div>

        <div class="conrad-spec-table" id="conrad-spec-table">
          ${data.specs.map(function(sp) {
            return `
              <div class="conrad-spec-row" data-category="${escapeHTML(sp.category)}">
                <span class="conrad-spec-param">${escapeHTML(sp.param)}</span>
                <span class="conrad-spec-val">${escapeHTML(sp.val)}</span>
              </div>
            `;
          }).join("")}
        </div>
      </div>
    </section>
    `;

    var comparisonHTML = `
    <section id="conrad-tech-comparison" class="conrad-compare-section">
      <div class="conrad-compare-inner">
        <div class="conrad-compare-header">
          <div class="conrad-kicker">${escapeHTML(comp.kicker || "03 // STRATEGIC ADVANTAGE")}</div>
          <h2 class="conrad-section-title">${escapeHTML(comp.title || "In-Situ Active Mitigation vs. Legacy Operations")}</h2>
          <p class="conrad-section-lead">${escapeHTML(comp.lead || "A direct operational and environmental comparison of active chemical sediment flocculation against unmitigated mining discharge and passive post-hoc monitoring.")}</p>
        </div>

        <div class="conrad-compare-table-wrap">
          <table class="conrad-compare-table">
            <thead>
              <tr>
                <th class="col-metric">${escapeHTML(compHeaders.metric || "PERFORMANCE DIMENSION")}</th>
                <th class="col-conrad">${escapeHTML(compHeaders.conrad || brand + " SYSTEM")}</th>
                <th class="col-legacy">${escapeHTML(compHeaders.legacy || "LEGACY UNMITIGATED / PASSIVE")}</th>
              </tr>
            </thead>
            <tbody>
              ${compRows.map(function(r) {
                return `
                  <tr>
                    <td class="col-metric">${escapeHTML(r.metric)}</td>
                    <td class="col-conrad">${r.conrad}</td>
                    <td class="col-legacy">${escapeHTML(r.legacy)}</td>
                  </tr>
                `;
              }).join("")}
            </tbody>
          </table>
        </div>
      </div>
    </section>
    `;

    return {
      specMatrixHTML: specMatrixHTML,
      comparisonHTML: comparisonHTML
    };
  }

  function isTechRoute() {
    var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    return p === "/technology" || p.startsWith("/technology/");
  }

  var currentMountedEdition = null;

  function ensureTechSections() {
    var onTech = isTechRoute();
    var specMatrix = document.getElementById("conrad-tech-spec-matrix");
    var compareSec = document.getElementById("conrad-tech-comparison");

    if (!onTech) {
      if (window.Conrad && typeof window.Conrad.ensureDispenserSection === "function") {
        window.Conrad.ensureDispenserSection(false, null);
      }
      if (specMatrix) specMatrix.remove();
      if (compareSec) compareSec.remove();
      currentMountedEdition = null;
      return;
    }

    var p3d = document.querySelector(".Product3DSlice");
    if (p3d) {
      p3d.remove();
      p3d = null;
    }
    var variations = document.querySelector(".ProductVariationsSlice");
    var header = document.querySelector(".ProductHeaderSlice");
    var qualities = document.querySelector(".ProductQualitiesSlice");

    var anchor = qualities || p3d || variations || header;
    if (!anchor) return;

    if (header) {
      var titleEl = header.querySelector("h1.titleWrapper span.title, h1.titleWrapper, .title");
      if (titleEl && titleEl.textContent !== "Autonomous Benthic Plume Mitigation Architecture") {
        titleEl.textContent = "Autonomous Benthic Plume Mitigation Architecture";
      }
    }

    var activeEdition = (window.Conrad && Conrad.edition) || "global";
    var needsRebuild = (currentMountedEdition !== activeEdition);

    if (needsRebuild && specMatrix) {
      specMatrix.remove();
      if (compareSec) compareSec.remove();
      specMatrix = null;
      compareSec = null;
    }

    currentMountedEdition = activeEdition;
    var htmlBlocks = generateTechHTML();
    var newlyMounted = false;

    if (!specMatrix) {
      var w = document.createElement("div");
      w.innerHTML = htmlBlocks.specMatrixHTML;
      specMatrix = w.firstElementChild;
      if (qualities) {
        qualities.parentNode.insertBefore(specMatrix, qualities);
      } else if (p3d && p3d.nextSibling) {
        p3d.parentNode.insertBefore(specMatrix, p3d.nextSibling);
      } else if (variations && variations.nextSibling) {
        variations.parentNode.insertBefore(specMatrix, variations.nextSibling);
      } else if (header && header.nextSibling) {
        header.parentNode.insertBefore(specMatrix, header.nextSibling);
      }
      newlyMounted = true;
    } else {
      if (qualities && specMatrix.nextElementSibling !== qualities && specMatrix !== qualities) {
        if (!compareSec || specMatrix.nextElementSibling !== compareSec || compareSec.nextElementSibling !== qualities) {
          qualities.parentNode.insertBefore(specMatrix, qualities);
        }
      } else if (!qualities && p3d && p3d.nextElementSibling !== specMatrix) {
        p3d.parentNode.insertBefore(specMatrix, p3d.nextSibling);
      }
    }

    if (!compareSec && specMatrix) {
      var w2 = document.createElement("div");
      w2.innerHTML = htmlBlocks.comparisonHTML;
      compareSec = w2.firstElementChild;
      specMatrix.parentNode.insertBefore(compareSec, specMatrix.nextSibling);
      newlyMounted = true;
    } else if (compareSec && specMatrix) {
      if (compareSec.previousElementSibling !== specMatrix) {
        specMatrix.parentNode.insertBefore(compareSec, specMatrix.nextSibling);
      }
    }

    if (window.Conrad && typeof window.Conrad.ensureDispenserSection === "function") {
      window.Conrad.ensureDispenserSection(true, specMatrix);
    }

    applyTechPhotosAndCredits();

    if (newlyMounted && window.Global && Global.lenis) {
      Global.lenis.resize();
    }
  }

  var TECH_QUALITY_MEDIA = [
    {
      src: "/assets/images/subsea/tech-01-chitosan.jpg",
      alt: "Chitosan biopolymer material for ternary bio-flocculant charge neutralisation",
      credit: "Image: Wikimedia Commons (CC BY-SA 2.0)"
    },
    {
      src: "/assets/images/subsea/tech-02-nodules-rov.png",
      alt: "ROV Deep Discoverer traversing a polymetallic nodule seafloor field",
      credit: "Image: NOAA Ocean Exploration (Public Domain)"
    },
    {
      src: "/assets/images/subsea/tech-03-ctd-rosette.jpg",
      alt: "Oceanographic CTD rosette water sampler prepared for salinity and turbidity profiling",
      credit: "Image: Ifremer / Wikimedia Commons (CC BY 4.0)"
    },
    {
      src: "/assets/images/subsea/tech-04-okeanos-vessel.jpg",
      alt: "NOAA Ship Okeanos Explorer conducting deep-sea research operations",
      credit: "Image: NOAA Ocean Explorer (Public Domain)"
    }
  ];

  var TECH_APP_MEDIA = [
    {
      src: "/assets/images/subsea/tech-05-seabed-sediment.png",
      alt: "Abyssal muddy seafloor sediment surveyed by ROV Deep Discoverer",
      credit: "Image: NOAA Ocean Exploration (Public Domain)"
    },
    {
      src: "/assets/images/subsea/tech-06-deep-discoverer.jpg",
      alt: "ROV Deep Discoverer operating above sedimented deep-sea terrain",
      credit: "Image: NOAA / Wikimedia Commons (CC BY-SA 2.0)"
    }
  ];

  function swapImageAndCredit(container, mediaItem) {
    if (!container || !mediaItem) return;
    var targetSrc = (typeof window.qualifyAssetUrl === "function")
      ? window.qualifyAssetUrl(mediaItem.src)
      : mediaItem.src;

    var figure = container.querySelector("figure.ResponsiveMedia") || (container.matches("figure") ? container : null);
    var host = figure || container;

    host.querySelectorAll(".conrad-video-placeholder, .ResponsiveVideo, video, picture source").forEach(function(el) {
      el.remove();
    });

    var imgs = container.querySelectorAll("img");
    if (!imgs.length) {
      var newImg = document.createElement("img");
      newImg.className = "ResponsiveImage loaded";
      newImg.style.width = "100%";
      newImg.style.height = "100%";
      newImg.style.objectFit = "cover";
      newImg.style.display = "block";
      host.appendChild(newImg);
      imgs = [newImg];
    }

    imgs.forEach(function(img) {
      if (img.hasAttribute("srcset")) img.removeAttribute("srcset");
      if (img.hasAttribute("data-src")) img.removeAttribute("data-src");
      if (img.hasAttribute("data-srcset")) img.removeAttribute("data-srcset");
      if (!img.src || !img.src.includes(mediaItem.src)) {
        img.src = targetSrc;
      }
      if (mediaItem.alt) img.alt = mediaItem.alt;

      if (!img.dataset.conradTechImgLocked) {
        img.dataset.conradTechImgLocked = targetSrc;
        new MutationObserver(function() {
          if (img.hasAttribute("srcset")) img.removeAttribute("srcset");
          if (img.dataset.conradTechImgLocked && !img.src.includes(mediaItem.src)) {
            img.src = img.dataset.conradTechImgLocked;
          }
        }).observe(img, { attributes: true, attributeFilter: ["src", "srcset"] });
      }
    });

    if (!container.dataset.conradTechHostObserved) {
      container.dataset.conradTechHostObserved = "true";
      new MutationObserver(function() {
        var curImgs = container.querySelectorAll("img");
        for (var j = 0; j < curImgs.length; j++) {
          if (!curImgs[j].src || !curImgs[j].src.includes(mediaItem.src)) {
            swapImageAndCredit(container, mediaItem);
            break;
          }
        }
      }).observe(container, { childList: true, subtree: true });
    }

    // Remove any stale credit outside figure
    if (figure && container !== figure) {
      container.querySelectorAll(":scope > .conrad-tech-credit").forEach(function(el) { el.remove(); });
    }

    var creditEl = host.querySelector(".conrad-tech-credit");
    if (!creditEl) {
      creditEl = document.createElement("div");
      creditEl.className = "conrad-tech-credit";
      host.appendChild(creditEl);
    }
    if (creditEl.textContent !== mediaItem.credit) {
      creditEl.textContent = mediaItem.credit;
    }
  }

  function applyTechPhotosAndCredits() {
    var qualityContents = document.querySelectorAll(".ProductQualitiesSlice .ProductQualityContent");
    qualityContents.forEach(function(contentEl, idx) {
      var wrap = contentEl.querySelector(".imageWrapper");
      if (wrap && idx < TECH_QUALITY_MEDIA.length) {
        swapImageAndCredit(wrap, TECH_QUALITY_MEDIA[idx]);
      }
    });

    var appBlocks = document.querySelectorAll(".ProductApplicationSlice .ProductApplicationBlock");
    if (!appBlocks.length) {
      var appMedia = document.querySelectorAll(".ProductApplicationSlice .ResponsiveMedia");
      appMedia.forEach(function(mediaEl, idx) {
        if (idx < TECH_APP_MEDIA.length) {
          swapImageAndCredit(mediaEl, TECH_APP_MEDIA[idx]);
        }
      });
    } else {
      appBlocks.forEach(function(block, idx) {
        // Remove any stray direct-child img if previously injected before .ResponsiveMedia mounted
        block.querySelectorAll(":scope > img").forEach(function(stray) { stray.remove(); });
        var mediaEl = block.querySelector(".ResponsiveMedia");
        if (mediaEl && idx < TECH_APP_MEDIA.length) {
          swapImageAndCredit(mediaEl, TECH_APP_MEDIA[idx]);
        }
      });
    }
  }

  window.ensureTechSections = ensureTechSections;
  if (window.Conrad) window.Conrad.ensureTechSections = ensureTechSections;

  window.addEventListener("conrad-locationchange", ensureTechSections);
  window.addEventListener("popstate", ensureTechSections);

  var lastTechRoute = null;
  function checkTechRoute() {
    var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    var specMatrix = document.getElementById("conrad-tech-spec-matrix");
    var activeEdition = (window.Conrad && Conrad.edition) || "global";
    if (p.includes("technology")) {
      if (!specMatrix || currentMountedEdition !== activeEdition) {
        ensureTechSections();
      } else {
        var mediaNodes = document.querySelectorAll(".ProductQualitiesSlice .ProductQualityContent .imageWrapper, .ProductApplicationSlice .ResponsiveMedia");
        for (var i = 0; i < mediaNodes.length; i++) {
          var nodeImgs = mediaNodes[i].querySelectorAll("img");
          var hasWrongImg = nodeImgs.length === 0;
          for (var j = 0; j < nodeImgs.length; j++) {
            if (!nodeImgs[j].src || !nodeImgs[j].src.includes("/assets/images/subsea/tech-")) {
              hasWrongImg = true;
              break;
            }
          }
          if (!mediaNodes[i].querySelector(".conrad-tech-credit") || hasWrongImg) {
            applyTechPhotosAndCredits();
            break;
          }
        }
      }
    }
  }
  setInterval(checkTechRoute, 150);

  if (document.readyState === "complete" || document.readyState === "interactive") {
    ensureTechSections();
  } else {
    document.addEventListener("DOMContentLoaded", ensureTechSections);
  }
})();
