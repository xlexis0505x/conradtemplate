/**
 * Conrad Prototype — Technology Route Specifications Matrix & Comparison Table
 * Deep-sea marine engineering specs, 6,000m pressure tolerance, ADCP telemetry.
 */

(function() {
  var escapeHTML = Conrad.util.escapeHTML;

  function getTechData() {
    var globalTech = (window.Conrad && Conrad.CONTENT_GLOBAL && Conrad.CONTENT_GLOBAL.tech) || {};
    var tech = (window.Conrad && Conrad.content && Conrad.content.get("tech")) || {};

    return {
      kicker: tech.kicker || globalTech.kicker || "02 // INDUSTRIAL SPECIFICATIONS",
      title: tech.title || globalTech.title || "Subsea Technical Envelope & Tolerances",
      lead: tech.lead || globalTech.lead || "Three-reagent flocculation plus a thermally activated mineral solidification blend, validated in 35‰ simulated seawater (pH 8.0 ± 0.2).",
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

    var validationHTML = `
        <div class="conrad-compare-header" style="margin-top: 3.5rem;">
          <div class="conrad-kicker">02B // BENCH VALIDATION RESULTS</div>
          <h3 class="conrad-section-title" style="font-size: 1.75rem;">Test Results — 35‰ Simulated Seawater</h3>
          <p class="conrad-section-lead" style="max-width: none !important; width: 100% !important;">200 mL units of 2.0 g/L kaolin, pH 8.0 ± 0.2, 300 rpm rapid mix, 5 min undisturbed settling from a 9.0 cm initial interface. Paired with a thermally activated calcined-kaolin mineral solidification blend. Exact dosing ratios and solidifier mass percentages are held as trade secrets.</p>
        </div>
        <div class="conrad-compare-table-wrap">
          <table class="conrad-compare-table conrad-validation-table">
            <thead>
              <tr>
                <th class="col-metric">REAGENT CONDITION (PER 200 mL)</th>
                <th class="val-num">5 MIN INTERFACE</th>
                <th class="val-num">DROP (cm)</th>
                <th class="val-num">TURBIDITY (NTU)</th>
                <th class="col-conrad val-num">REMOVAL (%)</th>
                <th>FLOC MORPHOLOGY</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="col-metric">Blank (Control — No Reagent)</td>
                <td class="val-num">7.6 cm</td>
                <td class="val-num">1.4 cm</td>
                <td class="val-num">620 NTU</td>
                <td class="col-conrad val-num">&mdash;</td>
                <td class="col-legacy">Misty fine clay, no visible flocs</td>
              </tr>
              <tr>
                <td class="col-metric">Under-Dosed Trial (Low Polymer)</td>
                <td class="val-num">5.2 cm</td>
                <td class="val-num">3.8 cm</td>
                <td class="val-num">150 NTU</td>
                <td class="col-conrad val-num"><strong>75.8%</strong></td>
                <td class="col-legacy">Sparse small flocs (&lt;100 &mu;m)</td>
              </tr>
              <tr>
                <td class="col-metric"><strong>Optimised Formula (Trade Secret)</strong> <span class="tag">OPTIMAL</span></td>
                <td class="val-num"><strong>3.4 cm</strong></td>
                <td class="val-num"><strong>5.6 cm</strong></td>
                <td class="val-num"><strong>42 NTU</strong></td>
                <td class="col-conrad val-num"><strong>93.2%</strong> <span class="tag">BEST</span></td>
                <td><strong>Dense compact flocs (100–500 &mu;m)</strong></td>
              </tr>
              <tr>
                <td class="col-metric">Over-Dosed Trial (Excess Polymer)</td>
                <td class="val-num">4.1 cm</td>
                <td class="val-num">4.9 cm</td>
                <td class="val-num">58 NTU</td>
                <td class="col-conrad val-num"><strong>90.6%</strong></td>
                <td class="col-legacy">Flattened medium flocs (excess viscosity)</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="conrad-section-lead" style="margin-top: 1rem; font-size: 0.85rem; max-width: none !important; width: 100% !important;">Sequential ordered dosing (chitosan &rarr; PAC &rarr; anionic PAM) produced denser flocs than 2-min interval dosing. Overdosing caused yellowing (excess PAC) and elevated viscosity (excess PAM). The defensible parts are process knowledge rather than one patent. The ratio and dosing sequence for abyssal clay in 35‰ seawater are trade secrets, disclosed only under NDA during pilot work; a competitor would need months of trials on the right sediment to rebuild them. We deliberately keep the recipe as a trade secret from the public and competitors rather than patenting it: patent filings cover the reagent dispenser, while weak enforcement in international waters makes publishing the formula impractical, so the formula stays private. Scaled-up verification conducted in a 7 L tank of 2.0 g/L kaolin simulated seawater.</p>
    `;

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
        ${validationHTML}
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
      if (window.Conrad && typeof window.Conrad.ensureCrawlerRelaySection === "function") {
        window.Conrad.ensureCrawlerRelaySection(false, null);
      }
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
    var rootPv = (window.Conrad && Conrad.claimPageView) ? Conrad.claimPageView("/technology") : document;
    if (!rootPv) return;
    var variations = rootPv.querySelector(".ProductVariationsSlice");
    var header = rootPv.querySelector(".ProductHeaderSlice");
    var qualities = rootPv.querySelector(".ProductQualitiesSlice");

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

    if (window.Conrad && typeof window.Conrad.ensureCrawlerRelaySection === "function" && specMatrix) {
      window.Conrad.ensureCrawlerRelaySection(true, specMatrix);
    }

    applyTechPhotosAndCredits();

    if (newlyMounted && window.Global && Global.lenis) {
      Global.lenis.resize();
    }
  }

  var TECH_QUALITY_MEDIA = [
    {
      src: "/assets/images/subsea/lab-reagent-bottles.jpg?v=20261222s",
      alt: "Labeled stock reagent bottles for chitosan, PAC, and anionic PAM",
      credit: ""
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
      src: "/assets/images/subsea/lab-tank-test.jpg?v=20261222m",
      alt: "Scaled-up 7 L simulated seabed tank showing settled flocculated kaolin sediment",
      credit: ""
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
    var targetSrc = Conrad.util.qualifyAssetUrl(mediaItem.src);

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
    if (!mediaItem.credit) {
      if (creditEl) creditEl.remove();
      return;
    }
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
          var isOwnLab = false;
          for (var j = 0; j < nodeImgs.length; j++) {
            var s = nodeImgs[j].src || "";
            if (s.includes("/assets/images/subsea/lab-")) {
              isOwnLab = true;
            } else if (!s.includes("/assets/images/subsea/tech-")) {
              hasWrongImg = true;
              break;
            }
          }
          if ((!isOwnLab && !mediaNodes[i].querySelector(".conrad-tech-credit")) || hasWrongImg) {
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
