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
    heroLead: "POSEIDON combines chitosan, polyaluminum chloride (PAC), and anionic polyacrylamide (PAM) with an active mineral solidification powder to settle deep-sea mining plumes — cutting turbidity 93.2% in 5 minutes.",
    
    // Stats Bar
    stats: [
      {
        value: "93.2%",
        label: "TURBIDITY REDUCTION",
        sub: "620 → 42 NTU in 5 min (2.0 g/L kaolin, 35‰)"
      },
      {
        value: "5.6 cm",
        label: "INTERFACE DROP / 5 MIN",
        sub: "9.0 → 3.4 cm vs. 1.4 cm untreated control"
      },
      {
        value: "US$0.24–0.73",
        label: "REAGENT COST / m³",
        sub: "~US$1.20/m³ including energy and labour costs"
      },
      {
        value: "100–500 μm",
        label: "COMPACT FLOC SIZE",
        sub: "Chitosan + PAC + anionic PAM + 20% solidifier"
      }
    ],

    // 7 Core Bento Cards
    bentoCards: [
      {
        title: "01 // Chitosan Charge Binding",
        subtitle: "Optimal {{metrics.chitosanOptimal}}",
        desc: "Bio-based coagulant aid initiates charge neutralisation on negative kaolin clay, cutting required PAC and PAM dosages.",
        image: "{{media.flocculation}}"
      },
      {
        title: "02 // PAC Coagulation",
        subtitle: "Optimal {{metrics.pacOptimal}}",
        desc: "Polyaluminum chloride neutralises remaining surface charges aggressively to destabilise fine silt into dense micro-clumps.",
        image: "{{media.manifold}}"
      },
      {
        title: "03 // Anionic PAM Bridging",
        subtitle: "Optimal {{metrics.pamOptimal}}",
        desc: "Long polymer chains bridge micro-clumps into dense 100–500 μm macro-flocs that settle 5.6 cm in 5 minutes (93.2% clearer).",
        image: "{{media.adcp}}"
      },
      {
        title: "04 // Mineral Solidification",
        subtitle: "Optimal 20% (80 mg / 200 mL)",
        desc: "85% calcined kaolin, 10% light-burned MgO, and 5% CaCl₂ stabilises flocculated sediment and maintains deposit integrity.",
        image: "{{media.digitalTwin}}"
      },
      {
        title: "05 // Built for G09 & ISA Rules",
        subtitle: "Permit-Ready Lab Data",
        desc: "Verified 620 → 42 NTU turbidity drop and settling metrics supporting SBMA G09, ISA EIA, and UN SDG 14 reporting.",
        image: "{{media.telemetry}}"
      },
      {
        title: "06 // Works in 35‰ Seawater",
        subtitle: "pH 8.0 ± 0.2 · 300 rpm Mix",
        desc: "Simultaneous dosing in order (chitosan → PAC → PAM) outperforms 2-min staged dosing in full-strength 35‰ seawater.",
        image: "{{media.offshoreSkid}}"
      },
      {
        title: "07 // Low-Dose & Cost-Ready",
        subtitle: "US$0.24–0.73 / m³ Reagents",
        desc: "Balanced low dosages avoid PAC yellowing and excess PAM viscosity seen at 2.0–3.0 mL, keeping reagent cost between US$0.24–0.73 / m³, and total cost of approximately US$1.20/m³ when accounting for energy and labour costs.",
        image: "{{media.pressureVessel}}"
      }
    ],

    scrubber: {
      kicker: "02 // HOW IT WORKS",
      title: "Crawler-Released 3-Part Flocculation",
      lead: "Four verified steps from fine clay plume to stabilised seabed deposit.",
      steps: [
        {
          heading: "01 // Chitosan Charge Binding",
          desc: "0.5 mL of 0.5% chitosan (12.5 mg/L) binds negatively charged kaolin clay and initiates micro-flocs."
        },
        {
          heading: "02 // PAC Coagulation",
          desc: "1.0 mL of 10 mg/mL PAC (50 mg/L) aggressively neutralises remaining charges to form dense micro-clumps."
        },
        {
          heading: "03 // Anionic PAM Bridging",
          desc: "1.0 mL of 25 mg/mL anionic PAM (125 mg/L) bridges micro-clumps into dense 100–500 μm macro-flocs."
        },
        {
          heading: "04 // Solidification & Settling",
          desc: "20% active mineral solidification powder (80 mg / 200 mL) stabilises the floc — 93.2% turbidity drop (620 → 42 NTU)."
        }
      ]
    }
  },

  // ── Business Route Content Overrides ──────────────────────
  biz: {
    kicker: "01 // OPPORTUNITY & POSITIONING",
    title: "Closing the Deep-Sea Plume Treatment Gap",
    lead: "We are the deep-sea plume mitigation innovator providing fast, eco-safe clarity for marine ecosystems amid rising seabed mining threats.",
    
    // Market Sizing TAM / SAM / SOM (aligned with Innovation Brief + China dredging)
    sizing: {
      kicker: "02 // MARKET SIZING & COMPETITION",
      title: "Cook Islands Pilots to CCZ & Dredging Scale",
      lead: "Starting with Cook Islands licence holders (CIC Limited, Moana Minerals, Cobalt Seabed Resources), expanding across 17 ISA nodule contracts in the CCZ and domestic marine dredging.",
      cards: [
        {
          stage: "SOM // INITIAL COMMERCIALISATION",
          cost: "2–3 Pilots",
          sub: "COOK ISLANDS BEACHHEAD",
          meta: [
            { label: "Targets", value: "CIC, Moana Minerals, CSR" },
            { label: "Secondary", value: "Marine eng. & env. consultants" },
            { label: "Goal", value: "1 pilot within 6 months" }
          ]
        },
        {
          stage: "SAM // POLYMETALLIC NODULES",
          cost: "17 Contracts",
          sub: "ISA PMN EXPLORATION",
          meta: [
            { label: "Core Region", value: "Clarion–Clipperton Zone (CCZ)" },
            { label: "Depth", value: "4,000–6,000 m seabed" },
            { label: "Driver", value: "Permit-timeline procurement" }
          ]
        },
        {
          stage: "OPERATOR BENCHMARK // NORI CCZ",
          cost: "US$130–390M / yr",
          sub: "ENV. BUDGET PER OPERATOR",
          meta: [
            { label: "Annual Opex", value: "~US$2.6B (10.5 Mt × $243.6/wmt)" },
            { label: "Env. Share", value: "5–15% of total opex" },
            { label: "CCZ Market", value: "Low single-digit billions" }
          ]
        },
        {
          stage: "CHINA & GLOBAL // DREDGING + ISA",
          cost: "US$14B – US$16B",
          sub: "DREDGING + 3 ISA MINERAL TYPES",
          meta: [
            { label: "China Infra", value: "CCCC (800M–1B m³/yr) & CNOOC" },
            { label: "Sediment", value: "~$3.5B @ $7–$10/ton" },
            { label: "Demand", value: "IEA: 4× minerals by 2040" }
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
          stat: "93.2% drop in 35‰ seawater",
          points: [
            "620 → 42 NTU in 5 min (5.6 cm interface drop)",
            "Simultaneous order: chitosan → PAC → anionic PAM",
            "20% calcined kaolin / MgO / CaCl₂ solidifier"
          ]
        },
        {
          letter: "E",
          name: "ENVIRONMENTAL",
          stat: "40–44 yr seabed recovery",
          points: [
            "Unmitigated tracks cut fauna by 37%",
            "Dense 100–500 μm flocs limit plume drift",
            "Chitosan cuts PAC & PAM dosage; aligned with SDG 14"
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
