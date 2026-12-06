/**
 * Conrad Prototype — China Edition Content Dictionary (POSEIDON)
 * Contains the POSEIDON edition branding, 6-factor PESTLE, Cook Islands TAM/SAM/SOM,
 * 16 ISA contractors pipeline, APA 7th references, and 8-letter P-O-S-E-I-D-O-N principles.
 * Rendered in 100% English per client requirements.
 */

window.Conrad = window.Conrad || {};

window.Conrad.CONTENT_CHINA = {
  edition: "china",
  companyName: "Poseidon",
  brandName: "POSEIDON",
  metaTitle: "Engineering Ocean Harmony: Next-Gen Sediment Control | POSEIDON",

  // ── Home Route Content Overrides ──────────────────────────
  home: {
    heroKicker: "MARINE ENVIRONMENTAL ENGINEERING // 2026",
    heroTitle: "Inspired by the Sea. Driven by Innovation.",
    heroLead: "POSEIDON mixes chitosan, plant starch, and bentonite into a bio-based crawler treatment that settles seabed mining plumes faster.",
    
    // Stats Bar
    stats: [
      {
        value: "+10% / yr",
        label: "CRITICAL MINERAL DEMAND",
        sub: "Annual clean-energy mineral growth (IEA 2026)"
      },
      {
        value: "-37%",
        label: "SEABED FAUNA LOSS",
        sub: "Fauna drop inside unmitigated tracks (Nature E&E, 2025)"
      },
      {
        value: "254,654 km²",
        label: "COOK ISLANDS EEZ",
        sub: "Three exploration areas (CIC, Moana, CSR)"
      },
      {
        value: "3-Part Formula",
        label: "BIO-BASED TREATMENT",
        sub: "Chitosan, plant starch & bentonite in 35 ppt seawater"
      }
    ],

    // 7 Core Bento Cards
    bentoCards: [
      {
        title: "01 // Chitosan Binding",
        subtitle: "Charge Binding ({{metrics.chitosanRange}})",
        desc: "Binds negatively charged abyssal clay in 35 ppt seawater without synthetic acrylamide monomers.",
        image: "{{media.flocculation}}"
      },
      {
        title: "02 // Plant-Starch Bridging",
        subtitle: "Floc Support ({{metrics.starchRange}})",
        desc: "Links chitosan-bound particles into tougher flocs that hold together in bottom currents.",
        image: "{{media.manifold}}"
      },
      {
        title: "03 // Bentonite Weighting",
        subtitle: "Mineral Ballast ({{metrics.bentoniteRange}})",
        desc: "Natural clay weights the floc matrix to speed settling and resist resuspension.",
        image: "{{media.adcp}}"
      },
      {
        title: "04 // Crawler-Mounted Release",
        subtitle: "Source Treatment",
        desc: "Dosed directly from existing mining crawlers into the discharge plume — no ship rebuilds.",
        image: "{{media.digitalTwin}}"
      },
      {
        title: "05 // Built for G09 & ISA Rules",
        subtitle: "Permit-Ready Data",
        desc: "Logs turbidity, suspended solids, and settling rates for SBMA G09 and ISA reviews.",
        image: "{{media.telemetry}}"
      },
      {
        title: "06 // Works in 35 ppt Seawater",
        subtitle: "0–35 ppt Salinity Sweep",
        desc: "Formulated for full-strength 35 ppt seawater where standard land flocculants lose strength.",
        image: "{{media.offshoreSkid}}"
      },
      {
        title: "07 // Safer for Marine Life",
        subtitle: "Bio-Based vs. Synthetic PAM",
        desc: "Replaces synthetic polyacrylamide with chitosan, starch, and clay to protect benthic life.",
        image: "{{media.pressureVessel}}"
      }
    ],

    scrubber: {
      kicker: "02 // HOW IT WORKS",
      title: "Crawler-Released Bio-Flocculation",
      lead: "Four steps from seafloor disturbance to settled sediment.",
      steps: [
        {
          heading: "01 // Seafloor Disturbance",
          desc: "Crawlers stir up fine clay plumes that cut seabed animal abundance by 37%."
        },
        {
          heading: "02 // Crawler Release",
          desc: "The crawler doses chitosan, plant starch, and bentonite directly into the wake."
        },
        {
          heading: "03 // Clumping & Weighting",
          desc: "Chitosan binds silt, starch holds flocs together, and bentonite weights them down."
        },
        {
          heading: "04 // Settling & Monitoring",
          desc: "Heavier flocs drop back onto the track while sensors log G09 and ISA data."
        }
      ]
    }
  },

  // ── Business Route Content Overrides ──────────────────────
  biz: {
    kicker: "01 // MARKET & VALUE",
    title: "Built for Seabed Plume Rules",
    lead: "Helping mining operators hit plume limits and permit targets without slowing operations.",
    
    // Market Sizing TAM / SAM / SOM
    sizing: {
      kicker: "02 // MARKET SIZING",
      title: "Cook Islands to Global & Dredging Scale",
      lead: "Start with Cook Islands trials, then expand to ISA concessions and marine dredging.",
      cards: [
        {
          stage: "INITIAL SOM // 3-YEAR PILOT",
          cost: "US$100k – US$300k",
          sub: "1 PILOT RESEARCH CONTRACT",
          meta: [
            { label: "Target", value: "CIC / Moana / CSR" },
            { label: "Scope", value: "Plume model & pilot skid" },
            { label: "Goal", value: "SBMA G09 baseline" }
          ]
        },
        {
          stage: "INITIAL SAM // COOK ISLANDS",
          cost: "US$450k – US$1.5M",
          sub: "3 LICENSED OPERATORS",
          meta: [
            { label: "Holders", value: "CIC, Moana Minerals, CSR" },
            { label: "Area", value: "254,654 km² EEZ" },
            { label: "Budget", value: "$150k–$500k / operator" }
          ]
        },
        {
          stage: "LOCAL TAM // COOK ISLANDS",
          cost: "US$1.5M – US$4.5M",
          sub: "3-YEAR SPEND ACROSS 3 LICENCES",
          meta: [
            { label: "Average", value: "$500k–$1.5M / operator" },
            { label: "Services", value: "Monitoring, modeling, trials" },
            { label: "Driver", value: "2023 Regs & SBMA G09" }
          ]
        },
        {
          stage: "CHINA & GLOBAL // DREDGING + SEABED",
          cost: "US$14B – US$16B",
          sub: "DREDGING + $6.18B→$65.56B SEABED",
          meta: [
            { label: "China Infra", value: "CCCC (800M–1B m³/yr) & CNOOC" },
            { label: "Sediment", value: "~$3.5B @ $7–$10/ton" },
            { label: "Seabed", value: "22 contracts (34.3% CAGR)" }
          ]
        }
      ]
    },

    // PESTLE Matrix
    pestle: {
      kicker: "03 // PESTLE ANALYSIS",
      title: "Policy, Market & Ocean Context",
      lead: "Key forces shaping deep-sea plume control and marine remediation.",
      factors: [
        {
          letter: "P",
          name: "POLITICAL",
          stat: "46 ISA states back a pause",
          points: [
            "Only exploration rules are binding today",
            "US unilateral licensing faces ISA pushback",
            "Cook Islands SBMA regulates its own EEZ"
          ]
        },
        {
          letter: "E",
          name: "ECONOMIC",
          stat: "+10%/yr demand · 2033 cost parity",
          points: [
            "IEA sees critical mineral demand doubling by 2040",
            "UBS projects land-mining cost parity by 2033",
            "Avoids 13k–50k+ RMB/ton imported synthetic PAM"
          ]
        },
        {
          letter: "S",
          name: "SOCIAL",
          stat: "High ocean concern, active NGOs",
          points: [
            "Low daily awareness of seabed mining itself",
            "WWF & NGOs push for a global moratorium",
            "Communities expect verifiable plume data"
          ]
        },
        {
          letter: "T",
          name: "TECHNOLOGICAL",
          stat: "Built for 35 ppt seawater",
          points: [
            "Standard PAM degrades in high salinity",
            "Tested across 0, 10, 20, and 35 ppt seawater",
            "Direct crawler dosing — no ship rebuilds"
          ]
        },
        {
          letter: "E",
          name: "ENVIRONMENTAL",
          stat: "40–44 yr seabed recovery",
          points: [
            "Unmitigated tracks cut fauna by 37%",
            "Faster settling limits wider plume drift",
            "Bio-based mix avoids acrylamide residue"
          ]
        },
        {
          letter: "L",
          name: "LEGAL",
          stat: "SBMA G09 & EIA mandates",
          points: [
            "Cook Islands Seabed Minerals Act 2019",
            "2023 Regulations mandate formal EIAs",
            "G09 guidelines require structured EMMPs"
          ]
        }
      ]
    },

    // Global Pipeline
    pipeline: {
      kicker: "04 // ADDRESSABLE CONCESSION PIPELINE",
      title: "Global Seabed Contract Opportunities",
      lead: "22 identifiable contract-level opportunities across the International Seabed Authority and sovereign Pacific exclusive economic zones.",
      regions: [
        { id: "ccz", lat: 13, lng: -135, jurisdiction: "ISA exploration contracts", resource: "Polymetallic nodules", name: "Clarion-Clipperton Zone (CCZ)", count: "17 Contracts", match: "★★★★★", actors: "NORI (Nauru/TMC), TOML (Tonga/TMC), GSR (Belgium), UKSR (UK), China Minmetals, DORD (Japan), OMS (Singapore), BGR (Germany)" },
        { id: "cook", lat: -21, lng: -160, jurisdiction: "Cook Islands SBMA licences", resource: "Polymetallic nodules", name: "Cook Islands EEZ", count: "3 Licences", match: "★★★★★", actors: "CIC Limited (211,545 km²), Moana Minerals (23,630 km²), Cobalt Seabed Resources (19,479 km²)" },
        { id: "cioc", lat: -10, lng: 75, jurisdiction: "ISA exploration contract", resource: "Polymetallic nodules", name: "Central Indian Ocean Basin", count: "1 Contract", match: "★★★★★", actors: "Government of India (Polymetallic Nodules)" },
        { id: "wpb", lat: 15, lng: 160, jurisdiction: "ISA exploration contract", resource: "Polymetallic nodules", name: "Western Pacific Basin", count: "1 Contract", match: "★★★★★", actors: "Beijing Pioneer Hi-Tech Development Corporation (China)" },
        { id: "ior", lat: -25, lng: 68, jurisdiction: "ISA exploration contracts", resource: "Polymetallic sulfides", name: "Indian Ocean Ridges", count: "5 Contracts", match: "★★★", actors: "COMRA (China), Republic of Korea, Germany (BGR), India (Polymetallic Sulfides)" },
        { id: "mar", lat: 26, lng: -45, jurisdiction: "ISA exploration contracts", resource: "Polymetallic sulfides", name: "Mid-Atlantic Ridge", count: "3 Contracts", match: "★★★", actors: "Yuzhmorgeologiya (Russia), Ifremer (France), Poland (Polymetallic Sulfides)" },
        { id: "wps", lat: 20, lng: 150, jurisdiction: "ISA exploration contracts", resource: "Cobalt-rich crusts", name: "Western Pacific Seamounts", count: "4 Contracts", match: "★★★", actors: "JOGMEC (Japan), COMRA (China), Russia, South Korea (Cobalt-Rich Crusts)" },
        { id: "cndr", lat: 30, lng: 122, jurisdiction: "Domestic dredging & remediation market", resource: "Dredged sediment", name: "China Marine Dredging & Coastal Remediation", count: "~$3.5B Accessible", match: "★★★★★", actors: "CCCC / CHEC (800M–1B m³/yr dredged material), CNOOC, Coastal Shoreline Restoration ($14B–$16B global market; $7–$10/ton)" }
      ]
    },

    contractors: []
  },

  // ── About Route Content Overrides ─────────────────────────
  about: {
    heroKicker: "ABOUT US // POSEIDON",
    heroTitle: "Inspired by the Sea. Driven by Innovation.",
    heroLead: "A five-person student team building bio-based plume mitigation for responsible deep-sea engineering.",
    
    // Origin Story Details
    storyTitle: "The Story Behind POSEIDON",
    storyParagraphs: [
      "In ancient Greek mythology, Poseidon was the god of the sea, a symbol of the ocean's immense power, mystery, and influence over the natural world.",
      "Inspired by this legacy, POSEIDON represents our ambition to explore the deep ocean while developing innovative solutions to its environmental challenges. Just as the sea has fascinated humanity for millennia, the deep ocean continues to hold unanswered questions and untapped scientific potential.",
      "Yet exploration must come with responsibility. As human activity extends further into the ocean, we believe that scientific progress should be accompanied by a commitment to protecting marine ecosystems.",
      "For us, POSEIDON is more than a name. It is a reminder of the relationship between humanity, technology, and the natural world — and of our responsibility to ensure that the ocean's future remains sustainable."
    ],

    // Interactive Acronym Board (P-O-S-E-I-D-O-N)
    acronymTitle: "What POSEIDON Stands For",
    acronymSubtitle: "Each letter reflects a principle that guides our mission.",
    acronym: [
      {
        letter: "P",
        word: "Protection",
        principle: "Safeguarding marine ecosystems through responsible innovation.",
        image: "{{media.aboutProtection}}"
      },
      {
        letter: "O",
        word: "Ocean",
        principle: "Placing the ocean at the heart of our research and development.",
        image: "{{media.aboutOcean}}"
      },
      {
        letter: "S",
        word: "Sustainability",
        principle: "Designing solutions with long-term environmental impact in mind.",
        image: "{{media.aboutSustainability}}"
      },
      {
        letter: "E",
        word: "Exploration",
        principle: "Investigating the deep sea and the challenges that remain unknown.",
        image: "{{media.aboutExploration}}"
      },
      {
        letter: "I",
        word: "Innovation",
        principle: "Turning scientific ideas into practical, effective solutions.",
        image: "{{media.aboutTechnology}}"
      },
      {
        letter: "D",
        word: "Discovery",
        principle: "Using experimentation and research to deepen our understanding.",
        image: "{{media.aboutDiscovery}}"
      },
      {
        letter: "O",
        word: "Observation",
        principle: "Examining environmental changes through evidence and scientific measurement.",
        image: "{{media.aboutObservation}}"
      },
      {
        letter: "N",
        word: "Navigation",
        principle: "Finding a path towards a more sustainable relationship between technology and the ocean.",
        image: "{{media.aboutNavigation}}"
      }
    ],

    // Mission & Vision
    mission: "The deep sea is one of the least understood environments on Earth, yet it faces growing pressures from human activities. POSEIDON seeks to bridge the gap between technological innovation and environmental responsibility. Through scientific research, engineering, and experimentation, we aim to develop practical approaches to deep-sea challenges while recognising the complexity and uncertainty of marine ecosystems. Our goal is not simply to advance what technology can do, but to explore how it can be used more responsibly.",
    vision: "We envision a future in which the exploration of the deep ocean and the protection of its ecosystems can progress together. By combining curiosity with scientific rigour and innovation with sustainability, POSEIDON aspires to contribute to a future where technological advancement does not come at the expense of the natural world. The ocean holds the unknown. We work towards a better way to understand and protect it.",
    teamStory: "POSEIDON was sparked by conversations between Wanjing and her parents, both maritime shipping and commercial logistics professionals with over 20 years of expertise. This curiosity led her to a documentary exploring the growing demand for seabed minerals in the clean energy transition, revealing a deeper dilemma: balancing resource extraction, ISA governance, and fragile marine biodiversity. Founded on UN Sustainable Development Goal 9 (Industry, Innovation and Infrastructure) and Goal 14 (Life Below Water), we assembled five teammates to make deep-sea resource extraction more environmentally responsible through bioflocculation technology.",

    // Contact Directory
    contact: {
      kicker: "02 // CONNECT WITH US",
      title: "Direct Inquiries",
      lead: "Have a question, an idea, or an opportunity to collaborate? We welcome conversations with fellow innovators, ocean researchers, and state/private engineering partners.",
      email: "teamposeidon@gmail.com",
      company: "POSEIDON"
    }
  }
};
