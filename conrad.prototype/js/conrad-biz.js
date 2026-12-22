/**
 * Conrad Prototype — Business Route Sections & Diligence Modal
 * Deep-sea mining commercial strategy, Cook Islands TAM/SAM/SOM, pipeline & PESTLE.
 */

(function() {

  var esc = Conrad.util.escapeHTML;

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

    var qUrl = Conrad.util.qualifyUrl;
    var dilemmaImg = qUrl("/assets/images/subsea/biz-01-plume-dilemma.jpg");
    var approachImg = qUrl("/assets/images/subsea/lab-flocs-beakers.jpg?v=20261222m");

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
            <div class="doctrine-badge">OPPORTUNITY // THE TREATMENT GAP</div>
            <h3 class="doctrine-title">Monitoring Without Removal</h3>
            <ul class="doctrine-list">
              <li><strong>Deep-Sea Impact:</strong> Plumes at 4,000–6,000 m threaten filter feeders, benthic habitats, and fragile marine ecosystems beyond extraction sites.</li>
              <li><strong>Treatment Gap:</strong> Numerical modelling, sensors, surveys, and ROVs monitor dispersion — they do not remove suspended particles before discharge.</li>
              <li><strong>Market Driver:</strong> ISA mandates EIAs &amp; monitoring; environmental management can reach <strong>15% of extraction opex</strong> while IEA projects clean-energy mineral demand could <strong>quadruple by 2040</strong>.</li>
            </ul>
            <div class="doctrine-img-wrap">
              <img src="${dilemmaImg}" alt="Uncontrolled Deep-Sea Particulate Plume" />
              <span class="conrad-tech-credit">Photo: NOAA Photo Library (Public Domain)</span>
            </div>
          </div>

          <div class="conrad-doctrine-card solution-card">
            <div class="doctrine-badge">${esc(brand)} // ONBOARD SOLUTION</div>
            <h3 class="doctrine-title">Bio-Based Flocculation &amp; Separation</h3>
            <ul class="doctrine-list">
              <li><strong>Source Capture:</strong> Integrates bio-based flocculation with solid-liquid separation to capture fine sediment onboard before wastewater discharge.</li>
              <li><strong>Verified Clarity:</strong> 0.5 mL chitosan (0.5%) + 1.0 mL PAC (10 mg/mL) + 1.0 mL anionic PAM (25 mg/mL) cuts turbidity <strong>93.2% (620 → 42 NTU)</strong> in 5 min; visibly clear within 10 min in simulated kaolin plumes.</li>
              <li><strong>Cost Basis:</strong> US$0.24–0.73 / m³ reagents (~US$1.20 / m³ including energy and labour costs) — addressing a layer monitoring tools alone cannot resolve.</li>
            </ul>
            <div class="doctrine-img-wrap">
              <img src="${approachImg}" alt="Flocculation test beakers showing rapid sediment settling and clear supernatant" />
            </div>
          </div>
        </div>

        <div class="conrad-biz-meta-grid">
          <div class="conrad-biz-meta-card">
            <div class="doctrine-badge">BUYER VS. USER</div>
            <p><strong>User:</strong> Onboard process or environmental engineer running treatment and watching discharge quality.</p>
            <p><strong>Buyer:</strong> Operations or environmental director owning the environmental budget and answering to regulators for permits — shaped by Sponsoring States, the ISA, and consultants before exploitation licences convert.</p>
          </div>
          <div class="conrad-biz-meta-card">
            <div class="doctrine-badge">INDUSTRY ECOSYSTEM</div>
            <p><strong>Regulators &amp; States:</strong> ISA (international waters), Cook Islands SBMA (EEZ), and sponsoring States overseeing contractor compliance.</p>
            <p><strong>Value Chain:</strong> Mining contractors (customers), marine engineering firms (integration partners), and scientific institutions (validation). ${esc(brand)} occupies the sediment treatment layer, complementing extraction and monitoring.</p>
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

        <div class="conrad-biz-comp-block">
          <h3 class="conrad-biz-subhead">Competitive Landscape — SNF &amp; Buckman vs. ${esc(brand)}</h3>
          <p class="conrad-biz-subnote">Global PAM leaders SNF and Buckman serve onshore and industrial markets, leaving deep-sea plume mitigation unserved. We are pre-revenue and have not yet proven large-scale ocean performance; next steps are simulated-seawater beaker tests (turbidity, floc size, settling rate, overdose risk) and contractor pilot partnerships.</p>
          <div class="conrad-compare-table-wrap">
            <table class="conrad-compare-table">
              <thead>
                <tr>
                  <th class="col-metric">PLAYER</th>
                  <th>CORE FOCUS</th>
                  <th>SETTLING &amp; CLARITY</th>
                  <th class="col-conrad">DEEP-SEA PLUME GAP</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td class="col-metric">SNF</td>
                  <td class="col-legacy">Global onshore wastewater treatment</td>
                  <td class="col-legacy">Doubles baseline 0.1–1 mm/s settling speed</td>
                  <td class="col-legacy">Engineered onshore — marine &amp; seabed plume gap</td>
                </tr>
                <tr>
                  <td class="col-metric">Buckman</td>
                  <td class="col-legacy">Industrial liquid chemical dosing</td>
                  <td class="col-legacy">Flocs in minutes; settling finishes in 30–60 min</td>
                  <td class="col-legacy">No solution for deep-sea mining plumes or benthic impact</td>
                </tr>
                <tr>
                  <td class="col-metric"><strong>${esc(brand)}</strong> <span class="tag">OURS</span></td>
                  <td><strong>Modular onboard deep-sea treatment</strong></td>
                  <td><strong>Visibly clear within 10 min (93.2% drop in 5 min)</strong></td>
                  <td class="col-conrad"><strong>Built for seafloor sediment dispersal &amp; marine ecosystems</strong></td>
                </tr>
              </tbody>
            </table>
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
          <h3 class="conrad-biz-subhead">
            Go-To-Market &amp; Three-Tier Business Model
          </h3>
          <p class="conrad-biz-subnote">
            <strong>Beachhead &amp; Channels:</strong> Launching via pilot projects in the Cook Islands (CIC Limited, Moana Minerals, Cobalt Seabed Resources) where exploitation licences hinge on environmental evidence. Promotion runs through direct B2B sales, industry exhibitions, technical presentations, and research collaborations, with port-side replenishment via scheduled container services (Maersk, MSC, Evergreen).
          </p>

          <div class="conrad-biz-meta-grid" style="margin-top: 0; margin-bottom: 2rem;">
            <div class="conrad-biz-meta-card">
              <div class="doctrine-badge">6-MONTH MILESTONE</div>
              <p>Secure <strong>1 mining contractor pilot project</strong> and establish collaborations with environmental organisations.</p>
            </div>
            <div class="conrad-biz-meta-card">
              <div class="doctrine-badge">2–3 YEAR MILESTONE</div>
              <p>Secure our <strong>first modular equipment and recurring reagent supply contract</strong> following onboard pilot validation.</p>
            </div>
          </div>

          <div class="conrad-pricing-grid">

            <!-- TIER 1: 1-TIME -->
            <div class="conrad-pricing-card">
              <div class="pricing-tier-badge">TIER 1 // 1-TIME</div>
              <div class="pricing-price">
                <span class="pricing-amount" style="font-size: 2.35rem;">1-Time</span>
              </div>
              <p class="pricing-tagline">One-time feasibility study, lab validation &amp; onboard readiness assessment.</p>
              <div class="pricing-divider"></div>
              <div class="pricing-includes-label">INCLUDES</div>
              <ul class="pricing-features">
                <li><span class="pricing-check">✓</span> Site-specific simulated-seawater test results</li>
                <li><span class="pricing-check">✓</span> Turbidity, floc size &amp; settling rate report</li>
                <li><span class="pricing-check">✓</span> Overdose &amp; viscosity risk screening</li>
                <li><span class="pricing-check">✓</span> Onboard integration &amp; compliance review</li>
                <li><span class="pricing-check">✓</span> SBMA G09 &amp; ISA EIA supporting documentation</li>
              </ul>
              <a href="mailto:${esc(email)}?subject=1-Time%20Feasibility%20Study%20Inquiry" class="pricing-cta pricing-cta--outline">Request Feasibility Study →</a>
            </div>

            <!-- TIER 2: RECURRING REAGENT — FEATURED -->
            <div class="conrad-pricing-card conrad-pricing-card--featured">
              <div class="pricing-featured-label">CORE RECURRING REVENUE</div>
              <div class="pricing-tier-badge pricing-tier-badge--featured">TIER 2 // REAGENT SUPPLY</div>
              <div class="pricing-price">
                <span class="pricing-currency">USD</span>
                <span class="pricing-amount">3.00</span>
                <span class="pricing-period">/ m³ treated</span>
              </div>
              <p class="pricing-tagline">Priced at US$0.24 / L of formulation on recurring supply.</p>
              <div class="pricing-divider"></div>
              <div class="pricing-includes-label">INCLUDES</div>
              <ul class="pricing-features">
                <li><span class="pricing-check">✓</span> Fixed-dose continuous formulation supply</li>
                <li><span class="pricing-check">✓</span> Pre-calibrated chitosan, PAC &amp; anionic PAM</li>
                <li><span class="pricing-check">✓</span> Batch QC &amp; settling verification</li>
                <li><span class="pricing-check">✓</span> Port-side replenishment (Maersk, MSC, Evergreen)</li>
              </ul>
              <a href="mailto:${esc(email)}?subject=Reagent%20Supply%20Inquiry" class="pricing-cta pricing-cta--primary">Request Supply Terms →</a>
            </div>

            <!-- TIER 3: LARGE-SCALE / LONG TERM -->
            <div class="conrad-pricing-card">
              <div class="pricing-tier-badge">TIER 3 // LARGE-SCALE / LONG TERM</div>
              <div class="pricing-price">
                <span class="pricing-amount" style="font-size: 1.85rem; line-height: 1.15;">Large-Scale / Long Term</span>
              </div>
              <p class="pricing-tagline">${isChina ? "Multi-year contracts &amp; systems for ISA fleets and China dredging." : "Multi-year equipment, fleet rollout &amp; continuous supply partnerships."}</p>
              <div class="pricing-divider"></div>
              <div class="pricing-includes-label">INCLUDES</div>
              <ul class="pricing-features">
                <li><span class="pricing-check">✓</span> Dedicated modular flocculation &amp; separation skids</li>
                <li><span class="pricing-check">✓</span> Full marine engineering &amp; loop integration</li>
                <li><span class="pricing-check">✓</span> Multi-year reagent supply &amp; priority port logistics</li>
                <li><span class="pricing-check">✓</span> Ongoing maintenance, calibration &amp; audits</li>
                <li><span class="pricing-check">✓</span> ${isChina ? "China dredging &amp; coastal deployment ($7–$10/ton)" : "Fleet-wide deployment &amp; engineering support"}</li>
              </ul>
              <a href="mailto:${esc(email)}?subject=Large-Scale%20Partnership%20Inquiry" class="pricing-cta pricing-cta--outline">Discuss Long-Term Partnership →</a>
            </div>

          </div>
        </div>
      </div>
    </section>
    `;

    return {
      doctrineHTML: doctrineHTML,
      economicsHTML: economicsHTML,
      factoryHTML: factoryHTML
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
      if (bizDisposer) { bizDisposer.dispose(); bizDisposer = null; }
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

    var rootPv = (window.Conrad && Conrad.claimPageView) ? Conrad.claimPageView("/business") : document;
    if (!rootPv) return;
    var richText = rootPv.querySelector(".TwoColumnRichText");
    var header = rootPv.querySelector(".ProductHeaderSlice");
    var anchor = richText || header;
    if (!anchor) return;

    var activeEdition = (window.Conrad && Conrad.edition) || "global";
    var isChina = (activeEdition === "china");

    // Update ProductHeaderSlice titles & lead text
    if (header) {
      header.classList.add("conrad-biz-header-slice");
      var titleEl = header.querySelector("h1.titleWrapper span.title, .title");
      if (titleEl && titleEl.dataset.customizedEdition !== activeEdition) {
        titleEl.dataset.customizedEdition = activeEdition;
        titleEl.innerText = "Commercial Strategy & Scale";
      }
      var para = header.querySelector(".paragraph1");
      if (para && para.dataset.customizedEdition !== activeEdition) {
        para.dataset.customizedEdition = activeEdition;
        para.innerHTML = "";
      }
      var paraHidden = header.querySelector(".paragraph1Hidden");
      if (paraHidden && paraHidden.dataset.customizedEdition !== activeEdition) {
        paraHidden.dataset.customizedEdition = activeEdition;
        paraHidden.innerHTML = "";
      }
      var para2 = header.querySelector(".paragraph2");
      if (para2 && para2.dataset.customizedEdition !== activeEdition) {
        para2.dataset.customizedEdition = activeEdition;
        para2.innerHTML = '<h5>Unlocking the Environmental License to Operate</h5><p>Autonomous In-Situ Sediment Control for Seabed Mining Concessions. Turning environmental compliance into a permitted, bankable commercial asset.</p>';
      }
      var para2Hidden = header.querySelector(".paragraph2Hidden");
      if (para2Hidden && para2Hidden.dataset.customizedEdition !== activeEdition) {
        para2Hidden.dataset.customizedEdition = activeEdition;
        para2Hidden.innerHTML = '<h5 aria-hidden="true">Unlocking the Environmental License to Operate</h5><p aria-hidden="true">Autonomous In-Situ Sediment Control for Seabed Mining Concessions. Turning environmental compliance into a permitted, bankable commercial asset.</p>';
      }
    }

    // Hide legacy TwoColumnRichText if still present in DOM
    if (richText) {
      richText.style.display = "none";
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

    if (factory && !globeInstance) {
      var globeRoot = factory.querySelector(".conrad-globe");
      if (globeRoot) {
        var scheduleGlobe = function() {
          if (isBizRoute() && document.contains(globeRoot)) mountGlobe(globeRoot);
        };
        if (typeof window.requestIdleCallback === "function") {
          window.requestIdleCallback(scheduleGlobe, { timeout: 250 });
        } else {
          setTimeout(scheduleGlobe, 80);
        }
      }
    }

    // Clean up removed PESTLE roadmap & diligence elements
    if (roadmap) {
      roadmap.remove();
      newlyMounted = true;
    }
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

  var bizDisposer = null;

  function bindModalEvents() {
    if (bizDisposer) bizDisposer.dispose();
    bizDisposer = Conrad.createDisposer();

    var openBtn = document.getElementById("conrad-open-diligence-btn");
    var closeBtn = document.getElementById("conrad-close-modal-btn");
    var backdrop = document.getElementById("conrad-modal-backdrop");
    var modal = document.getElementById("conrad-diligence-modal");
    var form = document.getElementById("conrad-diligence-form");
    var success = document.getElementById("diligence-success-msg");

    var modalCtrl = Conrad.ui.bindModal({
      modal: modal,
      openBtn: openBtn,
      closeBtn: closeBtn,
      backdrop: backdrop,
      disposer: bizDisposer
    });
    var closeModal = modalCtrl.close;

    if (form) {
      bizDisposer.listen(form, "submit", function(e) {
        e.preventDefault();
        var submitBtn = document.getElementById("diligence-submit-btn");
        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.innerText = "VERIFYING CREDENTIALS...";
        }
        bizDisposer.timeout(function() {
          if (success) success.style.display = "block";
          if (submitBtn) {
            submitBtn.innerText = "REQUEST SUBMITTED";
          }
          bizDisposer.timeout(closeModal, 2500);
        }, 800);
      });
    }
  }


  // ── Contract globe ────────────────────────────────────────
  var GLOBE_VER = (window.Conrad && Conrad.ASSET_VER) || "20261206";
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
      globeModulePromise = Conrad.loadEngine("/globe-engine.js", GLOBE_VER);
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
        Conrad.util.warn("[biz globe] WebGL unavailable", err);
        root.classList.add("no-webgl");
        return;
      }
      globeObserver = Conrad.ui.observeVisibility(stage, function(visible) {
        if (globeInstance) globeInstance.setPaused(!visible || document.hidden);
      }, { threshold: 0.02 });
      globeVisHandler = function() {
        if (!globeInstance) return;
        var r = stage.getBoundingClientRect();
        var onScreen = r.bottom > 0 && r.top < window.innerHeight;
        globeInstance.setPaused(document.hidden || !onScreen);
      };
      document.addEventListener("visibilitychange", globeVisHandler);
    }).catch(function(err) {
      Conrad.util.warn("[biz globe] failed to load engine", err);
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
    if (p !== lastBizRoute) {
      lastBizRoute = p;
      ensureBizTrack();
      return;
    }
    if (!isBizRoute()) return;
    if (window.Conrad && Conrad.isTransitioning && Conrad.isTransitioning()) return;
    var rootPv = (window.Conrad && Conrad.getActivePageView) ? Conrad.getActivePageView() : document;
    var richText = rootPv.querySelector(".TwoColumnRichText");
    var header = rootPv.querySelector(".ProductHeaderSlice");
    var doctrine = document.getElementById("conrad-biz-doctrine");
    var activeEdition = (window.Conrad && Conrad.edition) || "global";
    if (((richText || header) && !doctrine) || (doctrine && currentMountedEdition !== activeEdition)) {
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
