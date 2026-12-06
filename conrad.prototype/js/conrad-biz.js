/**
 * Conrad Prototype — Business Route Sections & Diligence Modal
 * Deep-sea mining commercial strategy, Cook Islands TAM/SAM/SOM, pipeline & PESTLE.
 */

(function() {

  function esc(str) {
    if (str == null) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function getBizData() {
    var globalBiz = (window.Conrad && Conrad.CONTENT_GLOBAL && Conrad.CONTENT_GLOBAL.biz) || {};
    var biz = (window.Conrad && Conrad.content && Conrad.content.get("biz")) || {};

    return {
      kicker: biz.kicker || globalBiz.kicker,
      title: biz.title || globalBiz.title,
      lead: biz.lead || globalBiz.lead,
      sizing: (biz.sizing && biz.sizing.cards && biz.sizing.cards.length) ? biz.sizing : (globalBiz.sizing || {}),
      pipeline: (biz.pipeline && biz.pipeline.regions && biz.pipeline.regions.length) ? biz.pipeline : (globalBiz.pipeline || {}),
      contractors: (biz.contractors && biz.contractors.length) ? biz.contractors : (globalBiz.contractors || []),
      pestle: (biz.pestle && biz.pestle.factors && biz.pestle.factors.length) ? biz.pestle : (globalBiz.pestle || {}),
      entryStrategy: biz.entryStrategy || globalBiz.entryStrategy,
      references: (biz.references && biz.references.length) ? biz.references : (globalBiz.references || [])
    };
  }

  function generateBizHTML() {
    var biz = getBizData();
    var brand = (window.Conrad && Conrad.content && Conrad.content.get("brandName")) || "DRUNKEAST";
    var isChina = (window.Conrad && Conrad.isChina);
    var sizingCards = (biz.sizing && biz.sizing.cards) || [];
    var pestleFactors = (biz.pestle && biz.pestle.factors) || [];
    var pipelineRegions = (biz.pipeline && biz.pipeline.regions) || [];
    var contractors = biz.contractors || [];

    var email = (window.Conrad && Conrad.content && Conrad.content.get("about.contact.email")) || (isChina ? "teamposeidon@gmail.com" : "teamdrunkeast@gmail.com");

    var doctrineHTML = `
    <section id="conrad-biz-doctrine" class="conrad-biz-section">
      <div class="conrad-biz-inner">
        <div class="conrad-biz-header">
          <div class="conrad-kicker">${biz.kicker ? esc(biz.kicker) : "01 // COMMERCIAL STRATEGY &amp; VALUE PROPOSITION"}</div>
          <h2 class="conrad-section-title">${biz.title ? esc(biz.title) : "Unlocking the Environmental License to Operate"}</h2>
          <p class="conrad-section-lead">${biz.lead ? esc(biz.lead) : "Seabed mineral developers face an existential hurdle: without verifiable sediment plume control, regulatory bodies cannot grant commercial exploitation contracts. " + esc(brand) + " turns environmental compliance into a permitted, defensible asset."}</p>
        </div>

        <div class="conrad-doctrine-grid">
          <div class="conrad-doctrine-card broken-card">
            <div class="doctrine-badge">THE UNMITIGATED PLUME DILEMMA</div>
            <h3 class="doctrine-title">Uncontrolled Sediment Dispersion</h3>
            <ul class="doctrine-list">
              <li><strong>Benthic Impact:</strong> Crawlers kick up plumes that cut track fauna by 37% (Nature E&amp;E, 2025).</li>
              <li><strong>Broken Options:</strong> Models only watch plumes drift; synthetic PAM is toxic and fails in 35 ppt seawater.</li>
              <li><strong>Permit Gate:</strong> ISA and Cook Islands SBMA G09 require structured EIA and EMMP proof.</li>
            </ul>
          </div>

          <div class="conrad-doctrine-card solution-card">
            <div class="doctrine-badge">THE ${esc(brand)} APPROACH</div>
            <h3 class="doctrine-title">Crawler-Released Bio-Flocculation</h3>
            <ul class="doctrine-list">
              <li><strong>3-Part Mix:</strong> Chitosan (${esc((window.Conrad && Conrad.METRICS && Conrad.METRICS.chitosanRange) || "0–3 mg/L")}), starch (${esc((window.Conrad && Conrad.METRICS && Conrad.METRICS.starchRange) || "0–120 mg/L")}), and bentonite (${esc((window.Conrad && Conrad.METRICS && Conrad.METRICS.bentoniteRange) || "0–20% dry mass")}).</li>
              <li><strong>Lower Overhead:</strong> Natural feedstocks avoid 13k–50k+ RMB/ton synthetic PAM and dosing skids.</li>
              <li><strong>Clear Roles:</strong> Env teams use it, operators pay for it, and regulators set the bar.</li>
            </ul>
            <div class="doctrine-img-wrap">
              <img src="${(typeof window.qualifyUrl === 'function') ? window.qualifyUrl((window.Conrad && Conrad.MEDIA && Conrad.MEDIA.collector) || '/assets/images/subsea/benthic-collector.jpg') : ((window.Conrad && Conrad.MEDIA && Conrad.MEDIA.collector) || '/assets/images/subsea/benthic-collector.jpg')}" alt="Deep-Sea Sediment Mitigation Operation" />
            </div>
          </div>
        </div>
      </div>
    </section>
    `;

    var economicsHTML = `
    <section id="conrad-biz-economics" class="conrad-biz-section">
      <div class="conrad-biz-inner">
        <div class="conrad-biz-header">
          <div class="conrad-kicker">${biz.sizing.kicker ? esc(biz.sizing.kicker) : "02 // MARKET SIZING &amp; EXPANSION RUNWAY"}</div>
          <h2 class="conrad-section-title">${biz.sizing.title ? esc(biz.sizing.title) : "From Island Testbed to Global Abyssal Concessions"}</h2>
          <p class="conrad-section-lead">${biz.sizing.lead ? esc(biz.sizing.lead) : "A structured beachhead strategy validating in-situ plume mitigation in the Cook Islands before expanding across global International Seabed Authority concessions."}</p>
        </div>

        <div class="conrad-runway-container">
          <div class="conrad-runway-track">
            ${sizingCards.map(function(card, idx) {
              var stepNum = "0" + (idx + 1);
              return `
                <div class="runway-step">
                  <div class="step-header">
                    <span class="step-num">${esc(stepNum)}</span>
                    <span class="step-stage">${esc(card.stage)}</span>
                  </div>
                  <div class="step-val">${esc(card.cost)}</div>
                  <div class="step-sub">${esc(card.sub)}</div>
                  <div class="step-divider"></div>
                  <div class="step-specs">
                    ${card.meta.map(function(m) {
                      return `
                        <div class="step-spec-row">
                          <span class="spec-label">${esc(m.label)}</span>
                          <span class="spec-data">${esc(m.value)}</span>
                        </div>
                      `;
                    }).join("")}
                  </div>
                </div>
              `;
            }).join("")}
          </div>
        </div>
      </div>
    </section>
    `;

    var factoryHTML = `
    <section id="conrad-biz-factory" class="conrad-biz-section">
      <div class="conrad-biz-inner">
        <div class="conrad-biz-header">
          <div class="conrad-kicker">${biz.pipeline.kicker ? esc(biz.pipeline.kicker) : "03 // ADDRESSABLE CONCESSION PIPELINE"}</div>
          <h2 class="conrad-section-title">${biz.pipeline.title ? esc(biz.pipeline.title) : "22 Global Seabed Concession Opportunities"}</h2>
          <p class="conrad-section-lead">${biz.pipeline.lead ? esc(biz.pipeline.lead) : "Identifiable contract opportunities spanning sovereign Pacific exclusive economic zones and International Seabed Authority (ISA) deep-ocean sectors."}</p>
        </div>

        <div class="conrad-globe" id="conrad-globe">
          <div class="conrad-globe-stage">
            <canvas class="conrad-globe-canvas" role="img" aria-label="Interactive globe of seabed contract regions. Use the region list to explore."></canvas>
            <div class="conrad-globe-tip" aria-hidden="true"></div>
            <div class="conrad-globe-hint">Drag to rotate &middot; select a marker</div>
            <div class="conrad-globe-note">Indicative locations</div>
          </div>
          <div class="conrad-globe-side">
            <div class="conrad-globe-side-head">
              <span>Regions</span>
              <span>${pipelineRegions.length}</span>
            </div>
            <ol class="conrad-globe-list">
              ${pipelineRegions.map(function(r, idx) {
                var num = "0" + (idx + 1);
                var rid = esc(r.id || ("r" + idx));
                var fit = (String(r.match || "").match(/\u2605/g) || []).length;
                var ops = splitActors(r.actors);
                return `
                <li class="conrad-globe-item" data-region="${rid}">
                  <button type="button" class="conrad-globe-row" aria-expanded="false" aria-controls="globe-detail-${rid}">
                    <span class="conrad-globe-num">${esc(num)}</span>
                    <span class="conrad-globe-name">${esc(r.name)}</span>
                    <span class="conrad-globe-count">${esc(r.count)}</span>
                  </button>
                  <div class="conrad-globe-detail" id="globe-detail-${rid}" role="region" aria-label="${esc(r.name)}">
                    <div class="conrad-globe-detail-inner">
                      <dl class="conrad-globe-facts">
                        ${r.jurisdiction ? `<div><dt>Framework</dt><dd>${esc(r.jurisdiction)}</dd></div>` : ""}
                        ${r.resource ? `<div><dt>Resource</dt><dd>${esc(r.resource)}</dd></div>` : ""}
                        <div><dt>Product fit</dt><dd><span class="conrad-globe-dots" aria-label="${fit} of 5">${[1,2,3,4,5].map(function(n){ return '<i class="' + (n <= fit ? "on" : "") + '"></i>'; }).join("")}</span></dd></div>
                      </dl>
                      <div class="conrad-globe-ops-label">Operators &amp; sponsors</div>
                      <ul class="conrad-globe-ops">
                        ${ops.map(function(o) { return "<li>" + esc(o) + "</li>"; }).join("")}
                      </ul>
                    </div>
                  </div>
                </li>`;
              }).join("")}
            </ol>
          </div>
        </div>

        <div class="conrad-contractors-section" style="margin-top: 2.5rem;">
          <h3 style="font-size: 1.15rem; font-weight: 700; color: #ffffff; margin-bottom: 0.5rem; letter-spacing: 0.05em; text-transform: uppercase;">
            Phased Go-To-Market &amp; Engagement Tiers
          </h3>
          <p style="font-size: 0.85rem; color: #8E9291; margin-bottom: 2rem;">
            Illustrative engagement structure aligned with our Cook Islands beachhead SOM ($100k–$300k) and 3-year contract expenditure assumptions ($200k–$600k/operator), scaling from monitoring pilots to commercial bio-flocculant supply.
          </p>

          <div class="conrad-pricing-grid">

            <!-- TIER 1: PILOT -->
            <div class="conrad-pricing-card">
              <div class="pricing-tier-badge">PHASE 1 // PILOT TRIAL</div>
              <div class="pricing-price">
                <span class="pricing-currency">USD</span>
                <span class="pricing-amount">100K–300K</span>
                <span class="pricing-period">/ pilot contract</span>
              </div>
              <p class="pricing-tagline">Cook Islands baseline trials and G09 data.</p>
              <div class="pricing-divider"></div>
              <div class="pricing-includes-label">INCLUDES</div>
              <ul class="pricing-features">
                <li><span class="pricing-check">✓</span> Site sediment &amp; 35 ppt calibration</li>
                <li><span class="pricing-check">✓</span> 3-material ratio tuning</li>
                <li><span class="pricing-check">✓</span> Turbidity &amp; settling report</li>
                <li><span class="pricing-check">✓</span> SBMA G09 &amp; ISA EMMP support</li>
                <li><span class="pricing-check">✓</span> Plume baseline modeling</li>
              </ul>
              <a href="mailto:${esc(email)}?subject=Pilot%20Trial%20Inquiry" class="pricing-cta pricing-cta--outline">Request Pilot Scope →</a>
            </div>

            <!-- TIER 2: OPERATOR — FEATURED -->
            <div class="conrad-pricing-card conrad-pricing-card--featured">
              <div class="pricing-featured-label">CORE CONCESSION TIER</div>
              <div class="pricing-tier-badge pricing-tier-badge--featured">PHASE 2 // OPERATOR PROGRAM</div>
              <div class="pricing-price">
                <span class="pricing-currency">USD</span>
                <span class="pricing-amount">200K–600K</span>
                <span class="pricing-period">/ 3-yr project</span>
              </div>
              <p class="pricing-tagline">Sea-trial integration for collector permits.</p>
              <div class="pricing-divider"></div>
              <div class="pricing-includes-label">EVERYTHING IN PILOT, PLUS</div>
              <ul class="pricing-features">
                <li><span class="pricing-check">✓</span> Sea-trial bio-flocculant supply</li>
                <li><span class="pricing-check">✓</span> Cost benchmark vs. synthetic PAM</li>
                <li><span class="pricing-check">✓</span> Crawler discharge mixing calibration</li>
                <li><span class="pricing-check">✓</span> Collector OEM integration support</li>
              </ul>
              <a href="mailto:${esc(email)}?subject=Operator%20Program%20Inquiry" class="pricing-cta pricing-cta--primary">Request Operator Program →</a>
            </div>

            <!-- TIER 3: FLEET ENTERPRISE -->
            <div class="conrad-pricing-card">
              <div class="pricing-tier-badge">PHASE 3 // FLEET SCALE</div>
              <div class="pricing-price">
                <span class="pricing-currency"></span>
                <span class="pricing-amount" style="font-size: 2.2rem;">Custom</span>
                <span class="pricing-period">/ multi-concession</span>
              </div>
              <p class="pricing-tagline">${isChina ? "Commercial supply for ISA fleets and China dredging." : "Commercial supply across multi-vessel concessions."}</p>
              <div class="pricing-divider"></div>
              <div class="pricing-includes-label">EVERYTHING IN OPERATOR, PLUS</div>
              <ul class="pricing-features">
                <li><span class="pricing-check">✓</span> Volume-tiered reagent supply</li>
                <li><span class="pricing-check">✓</span> Multi-concession dosing standards</li>
                <li><span class="pricing-check">✓</span> ${isChina ? "China dredging &amp; coastal option ($7–$10/ton)" : "Batch QA &amp; supply certification"}</li>
                <li><span class="pricing-check">✓</span> Annual dosage &amp; cost review</li>
              </ul>
              <a href="mailto:${esc(email)}?subject=Fleet%20Scale%20Proposal" class="pricing-cta pricing-cta--outline">Contact for Fleet Proposal →</a>
            </div>

          </div>

          <div class="pricing-footnote">
            Illustrative 3-year planning estimates pending customer validation. Inquiries: <a href="mailto:${esc(email)}" class="contact-email" style="color: #01B1C7; text-decoration: none;">${esc(email)}</a>.
          </div>
        </div>
      </div>
    </section>
    `;

    var roadmapHTML = `
    <section id="conrad-biz-roadmap" class="conrad-biz-section">
      <div class="conrad-biz-inner">
        <div class="conrad-biz-header">
          <div class="conrad-kicker">${biz.pestle.kicker ? esc(biz.pestle.kicker) : "04 // PESTLE STRATEGIC FRAMEWORK"}</div>
          <h2 class="conrad-section-title">${biz.pestle.title ? esc(biz.pestle.title) : "Sovereign, Ecological &amp; Regulatory Drivers"}</h2>
          <p class="conrad-section-lead">${biz.pestle.lead ? esc(biz.pestle.lead) : "A comprehensive macro-environmental evaluation anchoring our technology in legal frameworks, economic efficiency, and ocean preservation."}</p>
        </div>

        <div class="conrad-pestle-grid">
          ${pestleFactors.map(function(item, idx) {
            var num = "0" + (idx + 1);
            return `
              <div class="conrad-pestle-card">
                <div class="pestle-card-header">
                  <span class="pestle-num">${esc(num)} // ${esc(item.letter)}</span>
                  <span class="pestle-factor-tag">${esc(item.name)}</span>
                  ${item.stat ? `<span class="pestle-stat">${esc(item.stat)}</span>` : ""}
                </div>
                <div class="pestle-divider"></div>
                <ul class="pestle-point-list">
                  ${item.points.map(function(pt) {
                    return `<li class="pestle-point-item"><span class="pestle-bullet">—</span><span>${esc(pt)}</span></li>`;
                  }).join("")}
                </ul>
              </div>
            `;
          }).join("")}
        </div>
      </div>
    </section>
    `;

    return {
      doctrineHTML: doctrineHTML,
      economicsHTML: economicsHTML,
      factoryHTML: factoryHTML,
      roadmapHTML: roadmapHTML
    };
  }

  function isBizRoute() {
    var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    return p === "/business" || p.startsWith("/business/");
  }

  var currentMountedEdition = null;

  function ensureBizTrack() {
    var onBiz = isBizRoute();
    var doctrine = document.getElementById("conrad-biz-doctrine");
    var economics = document.getElementById("conrad-biz-economics");
    var factory = document.getElementById("conrad-biz-factory");
    var roadmap = document.getElementById("conrad-biz-roadmap");
    var ctaModal = document.getElementById("conrad-biz-diligence");

    if (!onBiz) {
      disposeGlobe();
      if (doctrine) doctrine.remove();
      if (economics) economics.remove();
      if (factory) factory.remove();
      if (roadmap) roadmap.remove();
      if (ctaModal) ctaModal.remove();
      var modalEl = document.getElementById("conrad-diligence-modal");
      if (modalEl) modalEl.remove();
      currentMountedEdition = null;
      return;
    }

    var richText = document.querySelector(".TwoColumnRichText");
    var header = document.querySelector(".ProductHeaderSlice");
    if (!richText) return;
    var anchor = richText;

    var activeEdition = (window.Conrad && Conrad.edition) || "global";
    var isChina = (activeEdition === "china");

    // Update ProductHeaderSlice titles & details
    if (header) {
      var titleEl = header.querySelector("h1.titleWrapper span.title, .title");
      if (titleEl && titleEl.dataset.customizedEdition !== activeEdition) {
        titleEl.dataset.customizedEdition = activeEdition;
        titleEl.innerText = "Commercial Strategy & Scale";
      }
      var para = header.querySelector(".paragraph1");
      if (para && para.dataset.customizedEdition !== activeEdition) {
        para.dataset.customizedEdition = activeEdition;
        para.innerHTML = isChina ? `
          <p class="detail">Global Seabed Concessions Pipeline</p>
          <p class="detail">In-Situ Plume Mitigation & Permitting</p>
          <p class="detail">Commercialization & Market Strategy</p>
        ` : `
          <p class="detail">PACIFIC &amp; GLOBAL SEABED CONCESSIONS</p>
          <p class="detail">IN-SITU PLUME MITIGATION &amp; SEABED LICENSING</p>
          <p class="detail">COMMERCIAL LICENSING ROADMAP</p>
        `;
      }
      var paraHidden = header.querySelector(".paragraph1Hidden");
      if (paraHidden && paraHidden.dataset.customizedEdition !== activeEdition) {
        paraHidden.dataset.customizedEdition = activeEdition;
        paraHidden.innerHTML = isChina ? `
          <p class="detail" aria-hidden="true">Global Seabed Concessions Pipeline</p>
          <p class="detail" aria-hidden="true">In-Situ Plume Mitigation & Permitting</p>
          <p class="detail" aria-hidden="true">Commercialization & Market Strategy</p>
        ` : `
          <p class="detail" aria-hidden="true">PACIFIC &amp; GLOBAL SEABED CONCESSIONS</p>
          <p class="detail" aria-hidden="true">IN-SITU PLUME MITIGATION &amp; SEABED LICENSING</p>
          <p class="detail" aria-hidden="true">COMMERCIAL LICENSING ROADMAP</p>
        `;
      }
    }

    // Update TwoColumnRichText
    if (richText) {
      var col1 = richText.querySelector(".column1 p, .column1");
      if (col1 && col1.dataset.customizedEdition !== activeEdition) {
        col1.dataset.customizedEdition = activeEdition;
        col1.innerHTML = '<p class="detail">THE COMMERCIAL LICENSING MODEL</p>';
      }
      var col2 = richText.querySelector(".column2 p, .column2");
      if (col2 && col2.dataset.customizedEdition !== activeEdition) {
        col2.dataset.customizedEdition = activeEdition;
        col2.innerHTML = '<p>Autonomous In-Situ Sediment Control for Seabed Mining Concessions. Turning environmental compliance into a permitted, bankable commercial asset.</p>';
      }
    }

    var needsRebuild = (currentMountedEdition !== activeEdition);

    if (needsRebuild && doctrine) {
      disposeGlobe();
      if (doctrine) doctrine.remove();
      if (economics) economics.remove();
      if (factory) factory.remove();
      if (roadmap) roadmap.remove();
      if (ctaModal) ctaModal.remove();
      var oldModal = document.getElementById("conrad-diligence-modal");
      if (oldModal) oldModal.remove();
      doctrine = null;
      economics = null;
      factory = null;
      roadmap = null;
      ctaModal = null;
    }

    currentMountedEdition = activeEdition;
    var htmlBlocks = generateBizHTML();
    var newlyMounted = false;

    // 1. Mount or reposition Doctrine
    if (!doctrine) {
      var w1 = document.createElement("div");
      w1.innerHTML = htmlBlocks.doctrineHTML;
      doctrine = w1.firstElementChild;
      anchor.parentNode.insertBefore(doctrine, anchor.nextSibling);
      newlyMounted = true;
    } else if (doctrine.previousElementSibling !== anchor) {
      anchor.parentNode.insertBefore(doctrine, anchor.nextSibling);
    }

    // 2. Mount or reposition Economics
    if (!economics && doctrine) {
      var w2 = document.createElement("div");
      w2.innerHTML = htmlBlocks.economicsHTML;
      economics = w2.firstElementChild;
      doctrine.parentNode.insertBefore(economics, doctrine.nextSibling);
      newlyMounted = true;
    } else if (economics && doctrine && economics.previousElementSibling !== doctrine) {
      doctrine.parentNode.insertBefore(economics, doctrine.nextSibling);
    }

    // 3. Mount or reposition Factory / Concession Pipeline
    if (!factory && economics) {
      var w3 = document.createElement("div");
      w3.innerHTML = htmlBlocks.factoryHTML;
      factory = w3.firstElementChild;
      economics.parentNode.insertBefore(factory, economics.nextSibling);
      newlyMounted = true;
    } else if (factory && economics && factory.previousElementSibling !== economics) {
      economics.parentNode.insertBefore(factory, economics.nextSibling);
    }

    if (factory) mountGlobe(factory.querySelector(".conrad-globe"));

    // 4. Mount or reposition Roadmap / PESTLE
    if (!roadmap && factory) {
      var w4 = document.createElement("div");
      w4.innerHTML = htmlBlocks.roadmapHTML;
      roadmap = w4.firstElementChild;
      factory.parentNode.insertBefore(roadmap, factory.nextSibling);
      newlyMounted = true;
    } else if (roadmap && factory && roadmap.previousElementSibling !== factory) {
      factory.parentNode.insertBefore(roadmap, factory.nextSibling);
    }

    // Clean up any lingering diligence elements
    var ctaModal = document.getElementById("conrad-biz-diligence");
    if (ctaModal) {
      ctaModal.remove();
      newlyMounted = true;
    }
    var modalEl = document.getElementById("conrad-diligence-modal");
    if (modalEl) modalEl.remove();

    if (newlyMounted && window.Global && Global.lenis) {
      Global.lenis.resize();
    }
  }

  function bindModalEvents() {
    var openBtn = document.getElementById("conrad-open-diligence-btn");
    var closeBtn = document.getElementById("conrad-close-modal-btn");
    var backdrop = document.getElementById("conrad-modal-backdrop");
    var modal = document.getElementById("conrad-diligence-modal");
    var form = document.getElementById("conrad-diligence-form");
    var success = document.getElementById("diligence-success-msg");

    function openModal() {
      if (modal) {
        modal.classList.add("open");
        modal.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
      }
    }

    function closeModal() {
      if (modal) {
        modal.classList.remove("open");
        modal.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
      }
    }

    if (openBtn) openBtn.addEventListener("click", openModal);
    if (closeBtn) closeBtn.addEventListener("click", closeModal);
    if (backdrop) backdrop.addEventListener("click", closeModal);

    window.addEventListener("keydown", function(e) {
      if (e.key === "Escape" && modal && modal.classList.contains("open")) {
        closeModal();
      }
    });

    if (form) {
      form.addEventListener("submit", function(e) {
        e.preventDefault();
        var submitBtn = document.getElementById("diligence-submit-btn");
        var isChina = (window.Conrad && Conrad.isChina);
        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.innerText = "VERIFYING CREDENTIALS...";
        }
        setTimeout(function() {
          if (success) success.style.display = "block";
          if (submitBtn) {
            submitBtn.innerText = "REQUEST SUBMITTED";
          }
          setTimeout(closeModal, 2500);
        }, 800);
      });
    }
  }


  // ── Contract globe ────────────────────────────────────────
  var GLOBE_VER = "20261129c";
  var globeInstance = null;
  var globeObserver = null;
  var globeVisHandler = null;
  var globeKeyHandler = null;
  var globeModulePromise = null;

  function splitActors(str) {
    return String(str || "").split(/,\s+(?![^()]*\))/).map(function(x) { return x.trim(); }).filter(Boolean);
  }

  function disposeGlobe() {
    if (globeObserver) { globeObserver.disconnect(); globeObserver = null; }
    if (globeVisHandler) { document.removeEventListener("visibilitychange", globeVisHandler); globeVisHandler = null; }
    if (globeKeyHandler) { document.removeEventListener("keydown", globeKeyHandler); globeKeyHandler = null; }
    if (globeInstance) { globeInstance.dispose(); globeInstance = null; }
  }

  function loadGlobeModule() {
    if (!globeModulePromise) {
      var url = window.qualifyAssetUrl ? window.qualifyAssetUrl("/globe-engine.js?v=" + GLOBE_VER) : "./globe-engine.js?v=" + GLOBE_VER;
      globeModulePromise = import(url);
    }
    return globeModulePromise;
  }

  function mountGlobe(root) {
    if (!root || root.dataset.globeMounted === "1") return;
    root.dataset.globeMounted = "1";
    disposeGlobe();

    var canvas = root.querySelector(".conrad-globe-canvas");
    var stage = root.querySelector(".conrad-globe-stage");
    var tip = root.querySelector(".conrad-globe-tip");
    var items = {};
    root.querySelectorAll(".conrad-globe-item").forEach(function(li) { items[li.getAttribute("data-region")] = li; });
    var regions = (getBizData().pipeline.regions || []).map(function(r, i) {
      return { id: r.id || ("r" + i), name: r.name, lat: r.lat, lng: r.lng };
    }).filter(function(r) { return typeof r.lat === "number"; });
    var nameById = {};
    regions.forEach(function(r) { nameById[r.id] = r.name; });
    var activeId = null;

    function setOpen(id) {
      Object.keys(items).forEach(function(k) {
        var open = (k === id);
        items[k].classList.toggle("is-active", open);
        items[k].querySelector(".conrad-globe-row").setAttribute("aria-expanded", open ? "true" : "false");
      });
    }

    function select(id) {
      if (!id || id === activeId) { clear(); return; }
      activeId = id;
      setOpen(id);
      if (globeInstance) globeInstance.focusRegion(id);
    }

    function clear() {
      activeId = null;
      setOpen(null);
      if (globeInstance) globeInstance.clearSelection();
    }

    Object.keys(items).forEach(function(k) {
      var btn = items[k].querySelector(".conrad-globe-row");
      btn.addEventListener("click", function() { select(k); });
      btn.addEventListener("mouseenter", function() { if (globeInstance && !activeId) globeInstance.hoverId = k; });
      btn.addEventListener("mouseleave", function() { if (globeInstance) globeInstance.hoverId = null; });
    });

    globeKeyHandler = function(e) {
      if (e.key === "Escape" && activeId) clear();
    };
    document.addEventListener("keydown", globeKeyHandler);

    loadGlobeModule().then(function(mod) {
      if (!canvas.isConnected) return;
      try {
        globeInstance = new mod.GlobeScene(canvas, {
          regions: regions,
          onSelect: function(id) { select(id); },
          onClear: clear,
          onHover: function(id, x, y) {
            if (!id) { tip.classList.remove("is-on"); return; }
            var r = stage.getBoundingClientRect();
            tip.textContent = nameById[id] || "";
            tip.style.transform = "translate(" + Math.round(x - r.left + 14) + "px," + Math.round(y - r.top + 14) + "px)";
            tip.classList.add("is-on");
          },
          onReady: function() { stage.classList.add("is-ready"); }
        });
      } catch (err) {
        console.warn("[biz globe] WebGL unavailable", err);
        root.classList.add("no-webgl");
        return;
      }
      globeObserver = new IntersectionObserver(function(entries) {
        if (globeInstance) globeInstance.setPaused(!entries[0].isIntersecting || document.hidden);
      }, { threshold: 0.02 });
      globeObserver.observe(stage);
      globeVisHandler = function() {
        if (!globeInstance) return;
        var r = stage.getBoundingClientRect();
        var onScreen = r.bottom > 0 && r.top < window.innerHeight;
        globeInstance.setPaused(document.hidden || !onScreen);
      };
      document.addEventListener("visibilitychange", globeVisHandler);
    }).catch(function(err) {
      console.warn("[biz globe] failed to load engine", err);
      root.classList.add("no-webgl");
    });
  }

  window.ensureBizTrack = ensureBizTrack;
  if (window.Conrad) window.Conrad.ensureBizTrack = ensureBizTrack;

  window.addEventListener("conrad-locationchange", ensureBizTrack);
  window.addEventListener("popstate", ensureBizTrack);

  var lastBizRoute = null;
  function checkBizRoute() {
    var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    var richText = document.querySelector(".TwoColumnRichText");
    var header = document.querySelector(".ProductHeaderSlice");
    var doctrine = document.getElementById("conrad-biz-doctrine");
    var activeEdition = (window.Conrad && Conrad.edition) || "global";
    if (p !== lastBizRoute || ((richText || header) && !doctrine) || (doctrine && currentMountedEdition !== activeEdition)) {
      lastBizRoute = p;
      ensureBizTrack();
    }
  }
  setInterval(checkBizRoute, 150);

  if (document.readyState === "complete" || document.readyState === "interactive") {
    ensureBizTrack();
  } else {
    document.addEventListener("DOMContentLoaded", ensureBizTrack);
    window.addEventListener("load", ensureBizTrack);
  }
})();
