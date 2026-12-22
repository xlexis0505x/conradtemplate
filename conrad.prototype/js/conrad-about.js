/**
 * Conrad Prototype — About Route Walk Alone Conveyor & Contact Section
 * High-performance diagonal card conveyor with GSAP inspection modal, rolling drum counter,
 * and dual-edition support (DRUNKEAST vs POSEIDON).
 */

// Shared Contact & Mission HTML generator
window.generateContactHTML = function(kicker, leadText) {
  var aboutData = (window.Conrad && Conrad.content && Conrad.content.get("about")) || {};
  var contactData = aboutData.contact || {};
  var isChina = (window.Conrad && Conrad.isChina);
  var company = isChina ? "POSEIDON" : "DRUNKEAST";
  var k = kicker || contactData.kicker || "02 // GET IN TOUCH";
  var l = leadText || contactData.lead || "Have a question, an idea, or an opportunity to collaborate? We welcome conversations with fellow innovators, ocean researchers, and mining concession operators.";
  var email = contactData.email || (isChina ? "teamposeidon@gmail.com" : "teamdrunkeast@gmail.com");
  var mission = aboutData.mission || "";
  var vision = aboutData.vision || "";
  var storyParas = aboutData.storyParagraphs || [];
  var teamStory = aboutData.teamStory || "";
  var teamMembers = aboutData.teamMembers || [];

  var teamBlockHTML = "";
  if (teamStory || teamMembers.length) {
    var membersText = teamMembers.map(function(m) {
      return "<strong style=\"color:#ffffff;\">" + m.name + " (" + m.role + ")</strong> — " + m.focus;
    }).join(" &nbsp;&middot;&nbsp; ");
    teamBlockHTML = `
      <div style="margin-top: 1.25rem; padding: 1.5rem 2rem; background: rgba(255,255,255,0.03); border-left: 2px solid #01B1C7;">
        <h3 style="font-size: 1.15rem; font-weight: 700; color: #ffffff; margin-bottom: 0.5rem;">Our Team &amp; Origin (UN SDG 9 &amp; 14)</h3>
        ${teamStory ? `<p style="font-size: 0.95rem; line-height: 1.6; color: rgba(255,255,255,0.75); margin: 0 0 0.85rem 0;">${teamStory}</p>` : ""}
        ${membersText ? `<p style="font-size: 0.92rem; line-height: 1.7; color: rgba(255,255,255,0.75); margin: 0;">${membersText}</p>` : ""}
      </div>
    `;
  }

  var storyHTML = "";
  if (storyParas.length) {
    storyHTML = `
      <div class="conrad-about-story-wrap" style="margin-bottom: 3.5rem; padding-bottom: 2.5rem; border-bottom: 1px solid rgba(255,255,255,0.1);">
        <div class="conrad-contact-kicker">01 // ORIGIN &amp; INSPIRATION</div>
        <h2 class="conrad-contact-title" style="margin-bottom: 1.5rem;">${aboutData.storyTitle || "The Story Behind " + company}</h2>
        ${storyParas.map(function(p) { return `<p class="conrad-contact-lead" style="margin-bottom: 1.25rem; max-width: 900px;">${p}</p>`; }).join("")}
        ${mission ? `<div style="margin-top: 2rem; padding: 1.5rem 2rem; background: rgba(255,255,255,0.03); border-left: 2px solid #ffffff;"><h3 style="font-size: 1.15rem; font-weight: 700; color: #ffffff; margin-bottom: 0.5rem;">Our Mission</h3><p style="font-size: 0.95rem; line-height: 1.6; color: rgba(255,255,255,0.7); margin: 0;">${mission}</p></div>` : ""}
        ${vision ? `<div style="margin-top: 1.25rem; padding: 1.5rem 2rem; background: rgba(255,255,255,0.03); border-left: 2px solid rgba(255,255,255,0.4);"><h3 style="font-size: 1.15rem; font-weight: 700; color: #ffffff; margin-bottom: 0.5rem;">Our Vision</h3><p style="font-size: 0.95rem; line-height: 1.6; color: rgba(255,255,255,0.7); margin: 0;">${vision}</p></div>` : ""}
        ${teamBlockHTML}
      </div>
    `;
  } else if (mission) {
    storyHTML = `
      <div class="conrad-about-story-wrap" style="margin-bottom: 3.5rem; padding-bottom: 2.5rem; border-bottom: 1px solid rgba(255,255,255,0.1);">
        <div class="conrad-contact-kicker">01 // OUR MISSION</div>
        <h2 class="conrad-contact-title" style="margin-bottom: 1.5rem;">Responsible Ocean Innovation</h2>
        <p class="conrad-contact-lead" style="margin-bottom: 1.25rem; max-width: 900px;">${mission}</p>
        ${teamBlockHTML}
      </div>
    `;
  }

  return `
      <div class="conrad-contact-inner">
        ${storyHTML}
        <div class="conrad-contact-header" id="conrad-direct-inquiries" style="scroll-margin-top: 90px;">
          <div class="conrad-contact-kicker">${k}</div>
          <h2 class="conrad-contact-title">Direct Inquiries</h2>
          <p class="conrad-contact-lead">
            ${l}
          </p>
        </div>

        <div class="conrad-contact-grid" style="grid-template-columns: 1fr;">
          <div class="conrad-contact-card primary-card" style="max-width: 720px;">
            <div class="conrad-card-badge">PRIMARY DIRECT CHANNEL</div>
            <div class="conrad-card-label">General Operations &amp; Ocean Partnerships</div>
            <button type="button" class="conrad-contact-email conrad-copy-email" data-copy-email="${email}" aria-label="Copy ${email}">
              <span>${email}</span>
              <svg class="conrad-copy-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
              <span class="conrad-copied-pop" role="status" aria-live="polite">Copied!</span>
            </button>
            <p class="conrad-card-note">Monitored directly by the ${company} engineering and research team.</p>
          </div>
        </div>
      </div>
  `;
};

// Delegated copy-to-clipboard handler for the direct inquiry email button
if (!window._conradCopyEmailBound) {
  window._conradCopyEmailBound = true;
  document.addEventListener("click", function(e) {
    var btn = e.target && e.target.closest("[data-copy-email]");
    if (!btn) return;
    e.preventDefault();
    e.stopPropagation();
    var text = btn.getAttribute("data-copy-email") || "";
    if (!text) return;

    function showCopied() {
      btn.classList.remove("is-copied");
      void btn.offsetWidth;
      btn.classList.add("is-copied");
      clearTimeout(btn._copiedTimer);
      btn._copiedTimer = setTimeout(function() {
        btn.classList.remove("is-copied");
      }, 1500);
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(showCopied).catch(function() {
        fallbackCopy(text, showCopied);
      });
    } else {
      fallbackCopy(text, showCopied);
    }
  });

  function fallbackCopy(text, cb) {
    try {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
    } catch (err) {}
    if (cb) cb();
  }
}

(function() {
  var DEFAULT_WALK_DATA = [
    {
      letter: "D",
      stage: "01 // DEEP-SEA",
      title: "Deep-sea",
      subtitle: "D — Deep-sea",
      desc: "Investigating the mysteries, extreme pressures, and environmental challenges of the deep ocean.",
      image: "/assets/images/subsea/about-d-exploration.jpg"
    },
    {
      letter: "R",
      stage: "02 // RESPONSIBILITY",
      title: "Responsibility",
      subtitle: "R — Responsibility",
      desc: "Acting as stewards of fragile abyssal ecosystems through accountable innovation.",
      image: "/assets/images/subsea/about-r-restoration.jpg"
    },
    {
      letter: "U",
      stage: "03 // UNDERSTANDING",
      title: "Understanding",
      subtitle: "U — Understanding",
      desc: "Deepening scientific insight through research, experimentation, and critical thinking.",
      image: "/assets/images/subsea/about-u-uncertainty.jpg"
    },
    {
      letter: "N",
      stage: "04 // NATURE",
      title: "Nature",
      subtitle: "N — Nature",
      desc: "Designing bio-based solutions inspired by and aligned with natural marine systems.",
      image: "/assets/images/subsea/about-n-navigation.jpg"
    },
    {
      letter: "K",
      stage: "05 // KNOWLEDGE",
      title: "Knowledge",
      subtitle: "K — Knowledge",
      desc: "Turning research and evidence into informed decisions.",
      image: "/assets/images/subsea/about-k-knowledge.jpg"
    },
    {
      letter: "E",
      stage: "06 // ENGINEERING",
      title: "Engineering",
      subtitle: "E — Engineering",
      desc: "Building practical, closed-loop hardware and dosing systems for real-world subsea deployment.",
      image: "/assets/images/subsea/biz-02-our-approach.jpg"
    },
    {
      letter: "A",
      stage: "07 // ADVANCEMENT",
      title: "Advancement",
      subtitle: "A — Advancement",
      desc: "Pushing forward marine science and mitigation performance with rigorous iteration.",
      image: "/assets/images/subsea/about-a-adaptation.jpg"
    },
    {
      letter: "S",
      stage: "08 // SUSTAINABILITY",
      title: "Sustainability",
      subtitle: "S — Sustainability",
      desc: "Balancing technological progress with long-term environmental responsibility.",
      image: "/assets/images/subsea/about-s-sustainability.jpg"
    },
    {
      letter: "T",
      stage: "09 // TRANSFORMATION",
      title: "Transformation",
      subtitle: "T — Transformation",
      desc: "Transforming how deep-sea operations manage sediment plumes to protect ocean futures.",
      image: "/assets/images/subsea/tech-06-deep-discoverer.jpg"
    }
  ];

  var GAP = 350;
  var ANGLE = -22;

  function getWalkData() {
    var acronym = (window.Conrad && Conrad.content && Conrad.content.get("about.acronym"));
    if (Array.isArray(acronym) && acronym.length) {
      return acronym.map(function(item, idx) {
        var num = idx + 1;
        var stageStr = (num < 10 ? "0" + num : num) + " // " + item.word.toUpperCase();
        var imgPath = Conrad.util.qualifyUrl(item.image);
        return {
          letter: item.letter,
          stage: stageStr,
          title: item.word,
          subtitle: item.letter + " \u2014 " + item.word,
          desc: item.principle,
          image: imgPath
        };
      });
    }
    return DEFAULT_WALK_DATA;
  }

  function generateWalkHTML() {
    var WALK_DATA = getWalkData();
    var brand = (window.Conrad && Conrad.content && Conrad.content.get("brandName")) || "DRUNKEAST";

    var lettersHTML = WALK_DATA.map(function(item, idx) {
      return '<div class="walkalone-letter-item" data-letter-idx="' + idx + '">' + item.letter + '</div>';
    }).join("");

    var cardsHTML = WALK_DATA.map(function(item, idx) {
      return `
        <div class="walkalone-card-item" data-walk-idx="${idx}" title="Click to inspect">
          <img class="walkalone-card-img" src="${item.image}" alt="${item.title}">
        </div>
      `;
    }).join("");

    var infoHTML = WALK_DATA.map(function(item, idx) {
      return `
        <div class="walkalone-info-item ${idx === 0 ? 'active' : ''}" data-step="${idx}">
          <div class="walkalone-info-stage">${item.stage}</div>
          <h2 class="walkalone-info-title">${item.title}</h2>
          <div class="walkalone-info-desc">${item.desc}</div>
        </div>
      `;
    }).join("");

    var lettersTrackHTML = WALK_DATA.map(function(item, idx) {
      return `<div class="walkalone-step-letter ${idx === 0 ? 'active' : ''}" data-step="${idx}" title="${item.stage}">${item.letter}</div>`;
    }).join("");

    return `
      <section id="conrad-walkalone-sticky">
        <div class="walkalone-diagonal-strip" id="walkalone-strip"></div>
        <div class="walkalone-stage">
          <div class="walkalone-cards-container" id="walkalone-cards-wrap">
            ${cardsHTML}
          </div>
        </div>
        <div class="walkalone-inspect-sheet" id="walkalone-inspect-sheet">
          <div class="walkalone-inspect-sheet-inner">
            <div class="walkalone-inspect-top">
              <span class="walkalone-inspect-badge" id="walkalone-inspect-badge"></span>
            </div>
            <h2 class="walkalone-inspect-title" id="walkalone-inspect-title"></h2>
            <div class="walkalone-inspect-subtitle" id="walkalone-inspect-subtitle"></div>
            <p class="walkalone-inspect-desc" id="walkalone-inspect-desc"></p>
            <div class="walkalone-inspect-hint">CLICK ANYWHERE OR ESC TO RETURN</div>
          </div>
        </div>
        <div class="walkalone-counter" id="walkalone-counter">
          <div class="walkalone-counter-inner">
            ${lettersHTML}
          </div>
        </div>
        <div class="walkalone-info-panel" id="walkalone-info">
          ${infoHTML}
        </div>
        <div class="walkalone-steps-indicator" id="walkalone-steps-nav" aria-label="${brand} navigation">
          ${lettersTrackHTML}
        </div>
      </section>
    `;
  }

  function generateContact() {
    return (typeof window.generateContactHTML === "function") 
      ? window.generateContactHTML("02 // GET IN TOUCH") 
      : "";
  }

  var isInspectOpen = false;
  var isInspectAnimating = false;
  var activeInspectIndex = -1;

  function openWalkInspect(card, index) {
    if (isInspectOpen || isInspectAnimating) return;
    isInspectAnimating = true;
    isInspectOpen = true;
    activeInspectIndex = index;

    if (window.Global && Global.lenis) {
      Global.lenis.stop();
    }

    var WALK_DATA = getWalkData();
    var data = WALK_DATA[index];
    if (!data) return;

    var track = document.getElementById("conrad-walkalone-track");
    var strip = document.getElementById("walkalone-strip");
    var cardsWrap = document.getElementById("walkalone-cards-wrap");
    var sheet = document.getElementById("walkalone-inspect-sheet");
    var counter = document.getElementById("walkalone-counter");
    var info = document.getElementById("walkalone-info");
    var nav = document.getElementById("walkalone-steps-nav");

    var badgeEl = document.getElementById("walkalone-inspect-badge");
    var titleEl = document.getElementById("walkalone-inspect-title");
    var subEl = document.getElementById("walkalone-inspect-subtitle");
    var descEl = document.getElementById("walkalone-inspect-desc");

    if (badgeEl) badgeEl.textContent = data.stage;
    if (titleEl) titleEl.textContent = data.title;
    if (subEl) subEl.textContent = data.subtitle;
    if (descEl) descEl.textContent = data.desc;

    if (strip) strip.classList.add("inspect-backdrop");

    if (window.gsap) {
      gsap.to(strip, {
        width: "160vw",
        rotation: 0,
        backgroundColor: "rgba(8, 8, 8, 0.96)",
        duration: 0.72,
        ease: "power3.inOut"
      });

      gsap.to(cardsWrap, {
        rotation: 0,
        duration: 0.72,
        ease: "power3.inOut"
      });

      var allCards = track.querySelectorAll(".walkalone-card-item");
      var heroW = Math.min(window.innerWidth * 0.58, 860);
      var heroH = Math.min(window.innerHeight * 0.42, 460);
      var cardY = -70;

      allCards.forEach(function(c, i) {
        if (i === index) {
          c.classList.add("inspecting");
          gsap.to(c, {
            xPercent: -50,
            yPercent: -50,
            x: 0,
            y: cardY,
            rotation: 0,
            width: heroW,
            height: heroH,
            scale: 1,
            opacity: 1,
            duration: 0.72,
            ease: "power3.inOut"
          });
        } else {
          var dir = (i < index) ? -1 : 1;
          gsap.to(c, {
            xPercent: -50,
            yPercent: -50,
            x: 0,
            y: dir * 1400,
            rotation: 0,
            opacity: 0,
            duration: 0.52,
            ease: "power2.inOut"
          });
        }
      });

      if (counter) gsap.to(counter, { opacity: 0, x: -60, duration: 0.45, ease: "power2.inOut" });
      if (info) gsap.to(info, { opacity: 0, x: 60, duration: 0.45, ease: "power2.inOut" });
      if (nav) gsap.to(nav, { opacity: 0, y: 20, duration: 0.45, ease: "power2.inOut" });

      if (sheet) {
        var sheetTopY = cardY + (heroH / 2) + 1;
        sheet.style.width = heroW + "px";
        sheet.classList.add("active");
        gsap.fromTo(sheet,
          { opacity: 0, xPercent: -50, y: sheetTopY + 30 },
          {
            opacity: 1,
            xPercent: -50,
            y: sheetTopY,
            duration: 0.5,
            delay: 0.32,
            ease: "power3.out",
            onComplete: function() {
              isInspectAnimating = false;
            }
          }
        );
      } else {
        isInspectAnimating = false;
      }
    } else {
      isInspectAnimating = false;
    }
  }

  function closeWalkInspect() {
    if (!isInspectOpen || isInspectAnimating) return;
    isInspectAnimating = true;

    var track = document.getElementById("conrad-walkalone-track");
    var strip = document.getElementById("walkalone-strip");
    var cardsWrap = document.getElementById("walkalone-cards-wrap");
    var sheet = document.getElementById("walkalone-inspect-sheet");
    var counter = document.getElementById("walkalone-counter");
    var info = document.getElementById("walkalone-info");
    var nav = document.getElementById("walkalone-steps-nav");

    if (strip) strip.classList.remove("inspect-backdrop");

    var WALK_DATA = getWalkData();

    if (window.gsap) {
      if (sheet) {
        gsap.to(sheet, {
          opacity: 0,
          y: "+=20",
          duration: 0.25,
          ease: "power2.in",
          onComplete: function() {
            sheet.classList.remove("active");
          }
        });
      }

      gsap.to(strip, {
        width: 440,
        rotation: -22,
        backgroundColor: "rgba(255, 255, 255, 0.04)",
        duration: 0.68,
        ease: "power3.inOut"
      });

      gsap.to(cardsWrap, {
        rotation: -22,
        duration: 0.68,
        ease: "power3.inOut"
      });

      var rect = track.getBoundingClientRect();
      var scrollDistance = track.offsetHeight - window.innerHeight;
      var progress = Math.max(0, Math.min(1, -rect.top / Math.max(1, scrollDistance)));
      var floatIndex = progress * (WALK_DATA.length - 1);

      var allCards = track.querySelectorAll(".walkalone-card-item");
      allCards.forEach(function(card, idx) {
        var d = idx - floatIndex;
        var y = d * GAP;
        var dist = Math.abs(d);
        var isNearby = dist <= 2.8;
        var targetOpacity = isNearby ? Math.max(0.12, 1 - dist * 0.42) : 0;
        var targetScale = isNearby ? Math.max(0.85, 1 - dist * 0.05) : 0.85;

        if (idx === activeInspectIndex) {
          gsap.to(card, {
            xPercent: -50,
            yPercent: -50,
            x: 0,
            y: y,
            rotation: -ANGLE,
            scale: targetScale,
            width: 360,
            height: 225,
            opacity: targetOpacity,
            duration: 0.68,
            ease: "power3.inOut",
            onComplete: function() {
              card.classList.remove("inspecting");
              gsap.set(allCards, { clearProps: "width,height" });
              isInspectOpen = false;
              isInspectAnimating = false;
              activeInspectIndex = -1;
              if (window.Global && Global.lenis) {
                Global.lenis.start();
              }
              updateWalkScroll();
            }
          });
        } else {
          if (isNearby) {
            card.style.display = "block";
            gsap.to(card, {
              xPercent: -50,
              yPercent: -50,
              x: 0,
              y: y,
              rotation: -ANGLE,
              scale: targetScale,
              opacity: targetOpacity,
              duration: 0.68,
              ease: "power3.inOut"
            });
          } else {
            card.style.display = "none";
            card.style.opacity = "0";
          }
        }
      });

      if (counter) gsap.to(counter, { opacity: 1, x: 0, duration: 0.55, ease: "power2.out" });
      if (info) gsap.to(info, { opacity: 1, x: 0, duration: 0.55, ease: "power2.out" });

      if (nav) {
        gsap.to(nav, {
          opacity: 1,
          y: 0,
          duration: 0.55,
          ease: "power2.out",
          onStart: function() {
            nav.style.pointerEvents = "auto";
          }
        });
      }
    } else {
      isInspectOpen = false;
      isInspectAnimating = false;
      activeInspectIndex = -1;
      if (window.Global && Global.lenis) {
        Global.lenis.start();
      }
      updateWalkScroll();
    }
  }

  var _cachedWalkTrack = null;
  var _cachedWalkSticky = null;
  var _cachedWalkStrip = null;
  var _cachedWalkNav = null;
  var _cachedWalkCards = null;
  var _cachedWalkLetters = null;
  var _cachedWalkInfoItems = null;
  var _cachedWalkStepLetters = null;

  function updateWalkScroll() {
    var track = _cachedWalkTrack;
    if (!track || !document.contains(track)) {
      track = document.getElementById("conrad-walkalone-track");
      if (!track) {
        _cachedWalkTrack = null;
        return;
      }
      _cachedWalkTrack = track;
      _cachedWalkSticky = document.getElementById("conrad-walkalone-sticky");
      _cachedWalkStrip = document.getElementById("walkalone-strip");
      _cachedWalkNav = document.getElementById("walkalone-steps-nav");

      _cachedWalkCards = Array.prototype.slice.call(track.querySelectorAll(".walkalone-card-item"));
      _cachedWalkLetters = Array.prototype.slice.call(track.querySelectorAll(".walkalone-letter-item"));
      _cachedWalkInfoItems = Array.prototype.slice.call(track.querySelectorAll(".walkalone-info-item"));
      _cachedWalkStepLetters = Array.prototype.slice.call(track.querySelectorAll(".walkalone-step-letter"));
    }

    var sticky = _cachedWalkSticky;
    var strip = _cachedWalkStrip;
    var nav = _cachedWalkNav;
    if (!track || !sticky || !strip) return;

    var WALK_DATA = getWalkData();
    var rect = track.getBoundingClientRect();
    var trackHeight = track.offsetHeight;
    var viewportHeight = window.innerHeight;
    var scrollDistance = trackHeight - viewportHeight;
    if (scrollDistance <= 0) return;

    var progress = Math.max(0, Math.min(1, -rect.top / scrollDistance));
    var numItems = WALK_DATA.length;
    var floatIndex = progress * (numItems - 1);
    var activeStep = Math.max(0, Math.min(numItems - 1, Math.round(floatIndex)));

    var stripW = 440;
    var sectionOpacity = 1;

    if (rect.top > 0) {
      var enterRatio = Math.max(0, Math.min(1, 1 - rect.top / (viewportHeight * 0.75)));
      var openEase = enterRatio * enterRatio * (3 - 2 * enterRatio);
      stripW = Math.max(0, 440 * openEase);
      sectionOpacity = openEase;
    } else {
      stripW = 440;
      sectionOpacity = 1;
    }

    sticky.style.opacity = sectionOpacity.toString();
    sticky.style.visibility = "visible";
    sticky.style.pointerEvents = "auto";

    if (!isInspectOpen && !isInspectAnimating) {
      strip.style.width = stripW + "px";
      strip.style.opacity = sectionOpacity.toString();

      var cardsLen = _cachedWalkCards ? _cachedWalkCards.length : 0;
      for (var i = 0; i < cardsLen; i++) {
        var card = _cachedWalkCards[i];
        var d = i - floatIndex;
        var y = d * GAP;
        var isNearby = Math.abs(d) <= 2.8;
        if (isNearby && sectionOpacity > 0.01) {
          card.style.display = "block";
          var distFromCenter = Math.abs(d);
          var opacity = Math.max(0.12, 1 - distFromCenter * 0.42) * sectionOpacity;
          var scale = Math.max(0.85, 1 - distFromCenter * 0.05) * (0.8 + 0.2 * sectionOpacity);
          card.style.transform = "translate(-50%, -50%) translateY(" + y + "px) rotate(" + (-ANGLE) + "deg) scale(" + scale + ")";
          card.style.opacity = opacity;
          card.style.zIndex = 10 - Math.round(distFromCenter);
        } else {
          card.style.display = "none";
          card.style.opacity = "0";
        }
      }

      var lettersLen = _cachedWalkLetters ? _cachedWalkLetters.length : 0;
      for (var j = 0; j < lettersLen; j++) {
        var letterEl = _cachedWalkLetters[j];
        var offset = j - floatIndex;
        if (Math.abs(offset) <= 1.4 && sectionOpacity > 0.01) {
          letterEl.style.display = "flex";
          var dist = Math.abs(offset);
          var opacityL = Math.max(0, 1 - dist * 0.72) * sectionOpacity;
          var scaleL = Math.max(0.72, 1 - dist * 0.2);
          var yPct = offset * 115;
          letterEl.style.transform = "translateY(" + yPct + "%) scale(" + scaleL + ")";
          letterEl.style.opacity = opacityL;
          if (dist < 0.38) {
            letterEl.style.color = "#ffffff";
          } else {
            letterEl.style.color = "rgba(255, 255, 255, 0.28)";
          }
        } else {
          letterEl.style.display = "none";
          letterEl.style.opacity = "0";
        }
      }

      var infoItemsLen = _cachedWalkInfoItems ? _cachedWalkInfoItems.length : 0;
      for (var k = 0; k < infoItemsLen; k++) {
        var item = _cachedWalkInfoItems[k];
        if (k === activeStep && sectionOpacity > 0.1) {
          item.classList.add("active");
        } else {
          item.classList.remove("active");
        }
      }

      var stepLettersLen = _cachedWalkStepLetters ? _cachedWalkStepLetters.length : 0;
      for (var l = 0; l < stepLettersLen; l++) {
        var stepEl = _cachedWalkStepLetters[l];
        if (l === activeStep) {
          stepEl.classList.add("active");
        } else {
          stepEl.classList.remove("active");
        }
      }

      var isPastOrEnd = (rect.bottom <= viewportHeight + 60) || (progress >= 0.985);
      if (isPastOrEnd || isInspectOpen) {
        if (nav) {
          nav.style.opacity = "0";
          nav.style.pointerEvents = "none";
          nav.style.transform = "translateX(-50%) translateY(14px)";
        }
      } else if (rect.top > 0) {
        if (nav) {
          nav.style.opacity = (Math.max(0, 1 - rect.top / 160) * sectionOpacity).toString();
          nav.style.pointerEvents = "auto";
          nav.style.transform = "translateX(-50%) translateY(0)";
        }
      } else if (!isInspectAnimating) {
        if (nav) {
          nav.style.opacity = sectionOpacity.toString();
          nav.style.pointerEvents = "auto";
          nav.style.transform = "translateX(-50%) translateY(0)";
        }
      }
    }
  }

  function goToWalkStep(targetStep) {
    var track = document.getElementById("conrad-walkalone-track");
    if (!track) return;
    var WALK_DATA = getWalkData();
    var targetProgress = targetStep / Math.max(1, (WALK_DATA.length - 1));
    var scrollDistance = track.offsetHeight - window.innerHeight;
    var targetScrollTop = track.offsetTop + targetProgress * scrollDistance;
    if (window.Global && Global.lenis) {
      Global.lenis.scrollTo(targetScrollTop);
    } else {
      window.scrollTo({ top: targetScrollTop, behavior: "smooth" });
    }
  }
  window.goToWalkStep = goToWalkStep;
  if (window.Conrad) window.Conrad.goToWalkStep = goToWalkStep;

  var eventsBound = false;
  function bindWalkEvents() {
    var track = document.getElementById("conrad-walkalone-track");
    if (!track) return;

    var cards = track.querySelectorAll(".walkalone-card-item");
    cards.forEach(function(card, idx) {
      card.addEventListener("click", function(e) {
        e.preventDefault();
        e.stopPropagation();
        if (isInspectAnimating) return;
        if (isInspectOpen) {
          closeWalkInspect();
        } else {
          openWalkInspect(card, idx);
        }
      });
    });

    var sheet = document.getElementById("walkalone-inspect-sheet");
    if (sheet) {
      sheet.addEventListener("click", function(e) {
        if (isInspectOpen && !isInspectAnimating) {
          e.preventDefault();
          e.stopPropagation();
          closeWalkInspect();
        }
      });
    }

    var strip = document.getElementById("walkalone-strip");
    if (strip) {
      strip.addEventListener("click", function(e) {
        if (isInspectOpen && !isInspectAnimating) {
          e.preventDefault();
          e.stopPropagation();
          closeWalkInspect();
        }
      });
    }

    var sticky = document.getElementById("conrad-walkalone-sticky");
    if (sticky) {
      sticky.addEventListener("click", function(e) {
        if (isInspectOpen && !isInspectAnimating) {
          closeWalkInspect();
        }
      });
    }

    var stepLetters = track.querySelectorAll(".walkalone-step-letter, .walkalone-step-dot");
    stepLetters.forEach(function(letterEl) {
      letterEl.addEventListener("click", function(e) {
        e.preventDefault();
        if (isInspectOpen) closeWalkInspect();
        var s = parseInt(letterEl.getAttribute("data-step"), 10);
        goToWalkStep(s);
      });
    });

    if (!eventsBound) {
      eventsBound = true;

      window.addEventListener("wheel", function(e) {
        if (isInspectOpen) {
          e.preventDefault();
          e.stopPropagation();
          if (!isInspectAnimating) {
            closeWalkInspect();
          }
        } else if (isInspectAnimating) {
          e.preventDefault();
          e.stopPropagation();
        }
      }, { passive: false });

      window.addEventListener("touchmove", function(e) {
        if (isInspectOpen) {
          e.preventDefault();
          e.stopPropagation();
          if (!isInspectAnimating) {
            closeWalkInspect();
          }
        } else if (isInspectAnimating) {
          e.preventDefault();
          e.stopPropagation();
        }
      }, { passive: false });

      if (window.Global && Global.lenis) {
        Global.lenis.on("scroll", function() {
          if (isInspectOpen && !isInspectAnimating) closeWalkInspect();
          updateWalkScroll();
        });
      } else {
        window.addEventListener("scroll", function() {
          if (isInspectOpen && !isInspectAnimating) closeWalkInspect();
          updateWalkScroll();
        }, { passive: true });
      }

      window.addEventListener("resize", function() {
        if (window.Global && Global.lenis) Global.lenis.resize();
        updateWalkScroll();
      }, { passive: true });

      document.addEventListener("keydown", function(e) {
        if (e.key === "Escape" || e.keyCode === 27) {
          if (isInspectOpen) closeWalkInspect();
        }
      });
    }

    updateWalkScroll();
  }

  function isAboutRoute() {
    var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    return p === "/about" || p.startsWith("/about/");
  }

  var currentMountedEdition = null;

  function ensureAboutTrack() {
    var onAbout = isAboutRoute();
    var track = document.getElementById("conrad-walkalone-track");
    var contact = document.getElementById("conrad-contact-block");

    if (!onAbout) {
      if (track) track.remove();
      if (contact) contact.remove();
      currentMountedEdition = null;
      return;
    }

    var rootPv = (window.Conrad && Conrad.claimPageView) ? Conrad.claimPageView("/about") : document;
    if (!rootPv) return;
    var hero = rootPv.querySelector(".PageHero");
    if (!hero) return;

    var activeEdition = (window.Conrad && Conrad.edition) || "global";
    var isChina = (activeEdition === "china");
    var aboutData = (window.Conrad && Conrad.content && Conrad.content.get("about")) || {};
    var heroKicker = aboutData.heroKicker || (isChina ? "ABOUT US // POSEIDON" : "WHO WE ARE // DRUNKEAST");
    var heroTitle = aboutData.heroTitle || (isChina ? "Inspired by the Sea. Driven by Innovation." : "Driven by Curiosity. Dedicated to Marine Restoration.");
    
    var h1 = hero.querySelector(".titleWrapper h1");
    if (h1 && h1.innerText !== heroKicker) {
      h1.innerText = heroKicker;
    }
    var h2 = hero.querySelector(".titleWrapper h2");
    if (h2 && h2.innerText !== heroTitle) {
      h2.innerText = heroTitle;
    }
    function syncAboutHeroImage(heroEl) {
      if (!heroEl) return;
      heroEl.classList.add("conrad-about-team-hero");
      var aboutHeroPath = Conrad.util.qualifyUrl("/assets/images/subsea/about-hero-team.jpg?v=" + ((window.Conrad && Conrad.ASSET_VER) || "20261221b"));
      var sources = heroEl.querySelectorAll("picture source");
      sources.forEach(function(s) {
        if (s.getAttribute("srcset") !== aboutHeroPath) {
          s.setAttribute("srcset", aboutHeroPath);
        }
      });
      var heroImg = heroEl.querySelector("img.ResponsiveImage, img");
      if (heroImg && (!heroImg.src.includes("about-hero-team") || heroImg.hasAttribute("srcset"))) {
        heroImg.src = aboutHeroPath;
        heroImg.removeAttribute("srcset");
        heroImg.alt = "DRUNKEAST / POSEIDON five-member student team in lab coats";
      }
    }
    syncAboutHeroImage(hero);

    var needsRebuild = (currentMountedEdition !== activeEdition);

    if (needsRebuild && track) {
      track.remove();
      if (contact) contact.remove();
      track = null;
      contact = null;
    }

    if (!track) {
      currentMountedEdition = activeEdition;
      var WALK_DATA = getWalkData();
      var div = document.createElement("div");
      div.id = "conrad-walkalone-track";
      div.style.height = (WALK_DATA.length * 68) + "vh";
      div.innerHTML = generateWalkHTML();
      hero.parentNode.insertBefore(div, hero.nextSibling);

      var nextBtn = hero.querySelector(".scrollToNext");
      if (nextBtn && !nextBtn._walkBound) {
        nextBtn._walkBound = true;
        nextBtn.addEventListener("click", function(e) {
          e.preventDefault();
          e.stopPropagation();
          var t = document.getElementById("conrad-walkalone-track");
          if (t) {
            var topPos = t.getBoundingClientRect().top + window.pageYOffset;
            if (window.Global && Global.lenis) {
              Global.lenis.scrollTo(topPos);
            } else {
              window.scrollTo({ top: topPos, behavior: "smooth" });
            }
          }
        }, true);
      }

      bindWalkEvents();
      if (window.Global && Global.lenis) {
        Global.lenis.resize();
      }
    } else if (hero.nextSibling !== track) {
      hero.parentNode.insertBefore(track, hero.nextSibling);
    }

    var currentTrack = document.getElementById("conrad-walkalone-track");
    if (currentTrack) {
      if (!contact || needsRebuild) {
        if (contact) contact.remove();
        var contactSec = document.createElement("section");
        contactSec.id = "conrad-contact-block";
        contactSec.className = "conrad-contact-section";
        contactSec.innerHTML = generateContact();
        currentTrack.parentNode.insertBefore(contactSec, currentTrack.nextSibling);
        if (window.Global && Global.lenis) {
          Global.lenis.resize();
        }
      } else if (currentTrack.nextSibling !== contact) {
        currentTrack.parentNode.insertBefore(contact, currentTrack.nextSibling);
      }

      if (window.location.hash === "#conrad-direct-inquiries" && !window._conradScrolledToContact) {
        window._conradScrolledToContact = true;
        setTimeout(function() {
          var target = document.getElementById("conrad-direct-inquiries");
          if (target) {
            if (window.Global && Global.lenis && typeof Global.lenis.scrollTo === "function") {
              Global.lenis.scrollTo(target, { offset: -90 });
            } else {
              target.scrollIntoView({ behavior: "smooth", block: "start" });
            }
          }
          setTimeout(function() { window._conradScrolledToContact = false; }, 1000);
        }, 250);
      }
    }
  }

  window.ensureAboutTrack = ensureAboutTrack;
  if (window.Conrad) window.Conrad.ensureAboutTrack = ensureAboutTrack;

  window.addEventListener("conrad-locationchange", ensureAboutTrack);

  var lastAboutRoute = null;
  function checkAboutRoute() {
    var p = (window.getAppPath ? window.getAppPath() : window.location.pathname.replace(/\/$/, "")) || "/";
    var hero = document.querySelector(".PageHero");
    var track = document.getElementById("conrad-walkalone-track");
    var activeEdition = (window.Conrad && Conrad.edition) || "global";
    var heroImg = hero ? hero.querySelector("img.ResponsiveImage, img") : null;
    var heroNeedsSwap = isAboutRoute() && heroImg && !heroImg.src.includes("about-hero-team");
    if (p !== lastAboutRoute || (hero && !track) || (track && currentMountedEdition !== activeEdition) || heroNeedsSwap) {
      lastAboutRoute = p;
      ensureAboutTrack();
    }
  }
  window.addEventListener("popstate", checkAboutRoute);
  setInterval(checkAboutRoute, 150);

  if (document.readyState === "complete" || document.readyState === "interactive") {
    ensureAboutTrack();
  } else {
    document.addEventListener("DOMContentLoaded", ensureAboutTrack);
    window.addEventListener("load", ensureAboutTrack);
  }
})();
