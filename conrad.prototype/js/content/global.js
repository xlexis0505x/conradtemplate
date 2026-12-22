/**
 * Conrad Prototype — Global Content Dictionary (DRUNKEAST)
 * Baseline content for the deep-sea mining plume mitigation platform.
 */

window.Conrad = window.Conrad || {};

window.Conrad.CONTENT_GLOBAL = {
  edition: "global",
  companyName: "DrunkEast",
  brandName: "DRUNKEAST",
  metaTitle: "Deep-Sea Plume Mitigation & Environmental Safeguards | DRUNKEAST",
  
  // ── Home Route Content ────────────────────────────────────
  home: {
    heroKicker: "DEEP-SEA PLUME MITIGATION // 2026",
    heroTitle: "Because Net Zero Should Not Cost Us the Ocean",
    heroLead: "DrunkEast combines chitosan, polyaluminum chloride (PAC), and anionic polyacrylamide (PAM) with an active mineral solidification blend to settle deep-sea mining plumes — cutting turbidity 93.2% in 5 minutes.",
    
    // Stats Bar (Directly below video)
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
        sub: "Chitosan + PAC + anionic PAM + mineral solidifier"
      }
    ],

    // 7 Core Subsystem Bento Cards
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
        subtitle: "Proprietary Mineral Blend",
        desc: "A thermally activated calcined-kaolin mineral blend with alkaline activators stabilises compacted flocs and maintains seabed deposit integrity.",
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
        desc: "Balanced low dosages avoid PAC yellowing and excess PAM viscosity seen at elevated doses, keeping reagent cost between US$0.24–0.73 / m³, and total cost of approximately US$1.20/m³ when accounting for energy and labour costs.",
        image: "{{media.pressureVessel}}"
      }
    ],

    // Interactive Scrubber Steps
    scrubber: {
      kicker: "02 // HOW IT WORKS",
      title: "Onboard Crawler 3-Part Flocculation",
      lead: "Four verified steps from fine clay plume to stabilised seabed deposit.",
      steps: [
        {
          heading: "01 // Chitosan Charge Binding",
          desc: "Bio-based chitosan binds negatively charged kaolin clay, neutralises initial surface charges, and starts micro-floc formation."
        },
        {
          heading: "02 // PAC Coagulation",
          desc: "Polyaluminum chloride aggressively neutralises remaining charges to destabilise fine clay and form dense micro-clumps."
        },
        {
          heading: "03 // Anionic PAM Bridging",
          desc: "Long-chain anionic PAM acts as a molecular bridge, linking micro-clumps into dense 100–500 μm macro-flocs that sink rapidly."
        },
        {
          heading: "04 // Solidification & Settling",
          desc: "A thermally activated mineral solidification blend stabilises the compacted floc — achieving 93.2% turbidity removal (620 → 42 NTU)."
        }
      ]
    }
  },

  // ── Tech Route Content ────────────────────────────────────
  tech: {
    product: {
      kicker: "01 // HARDWARE PROTOTYPE · BENCH & CRAWLER",
      title: "Portable Settling-Solidification Dispenser",
      desc: "Stores, meters, mixes, and doses our three-part bio-flocculant directly into seafloor plumes.",
      cta: "INSPECT 3D PROTOTYPE",
      metrics: [
        { label: "CAD ENVELOPE", value: "557 × 525 × 336 mm" },
        { label: "CRAWLER MODULE", value: "828 × 512 × 496 mm" },
        { label: "CARTRIDGE UNIT", value: "164 × 444 × 164 mm" },
        { label: "CARTRIDGES", value: "3 × Modular" }
      ]
    },
    kicker: "02 // FORMULATION & LAB DATA",
    title: "Chitosan–PAC–PAM System & Validation",
    lead: "Three-reagent flocculation plus a thermally activated mineral solidification blend, validated in 35‰ simulated seawater (pH 8.0 ± 0.2). Exact ratios are held as trade secrets.",
    tabs: [
      { filter: "all", label: "ALL" },
      { filter: "chassis", label: "FORMULATION" },
      { filter: "dosing", label: "DOSAGE & MIXING" },
      { filter: "sensing", label: "SETTLING & TURBIDITY" },
      { filter: "materials", label: "SOLIDIFICATION" },
      { filter: "interfaces", label: "COST & COMPLIANCE" }
    ],
    schematics: [
      {
        schematic: "all",
        image: "{{media.collector}}",
        badge: "OVERVIEW // THREE-REAGENT + SOLIDIFIER",
        title: "Onboard Crawler Chitosan–PAC–Anionic PAM System",
        tag: "CHITOSAN · PAC · ANIONIC PAM · MINERAL SOLIDIFIER // 35‰ SEAWATER"
      },
      {
        schematic: "chassis",
        image: "{{media.flocculation}}",
        badge: "CHEMISTRY // PROPRIETARY RECIPE",
        title: "SEQUENTIAL 3-REAGENT SYSTEM (TRADE SECRET)",
        tag: "OPTIMAL RATIOS DISCLOSED UNDER NDA ONLY"
      },
      {
        schematic: "dosing",
        image: "{{media.manifold}}",
        badge: "DOSAGE ORDER // 300 RPM MIX",
        title: "SEQUENTIAL ORDERED DOSING",
        tag: "CHITOSAN → PAC → ANIONIC PAM // 5 MIN SETTLING"
      },
      {
        schematic: "sensing",
        image: "{{media.adcp}}",
        badge: "LAB RESULTS // 93.2% REMOVAL",
        title: "620 → 42 NTU · 5.6 cm INTERFACE DROP",
        tag: "DENSE 100–500 μm FLOCS IN 5 MIN"
      },
      {
        schematic: "materials",
        image: "{{media.pressureVessel}}",
        badge: "SOLIDIFICATION // PROPRIETARY BLEND",
        title: "ACTIVE MINERAL SOLIDIFICATION POWDER",
        tag: "THERMALLY ACTIVATED KAOLIN-BASED BLEND"
      },
      {
        schematic: "interfaces",
        image: "{{media.telemetry}}",
        badge: "UNIT ECONOMICS // COMPLIANCE",
        title: "US$0.24–0.73 / m³ REAGENT COST",
        tag: "~US$1.20/m³ INCL. ENERGY & LABOUR · SBMA G09 & ISA"
      }
    ],
    specs: [
      { category: "chassis", param: "FLOCCULATION FORMULA", val: "Chitosan (bio-based aid) + Polyaluminum Chloride (PAC) + Anionic PAM (long-chain polymer)" },
      { category: "chassis", param: "OPTIMAL DOSING RATIO", val: "Held as a trade secret (disclosed under NDA during pilot partnerships); hardware designs filed separately" },
      { category: "chassis", param: "TEST BASELINE", val: "2.0 g/L kaolin in 35‰ simulated seawater (6-salt blend), pH 8.0 ± 0.2 (plus 7 L tank scale-up)" },
      { category: "dosing", param: "MIXING & ADDITION ORDER", val: "{{metrics.mixingSchedule}}" },
      { category: "dosing", param: "OVERDOSING LIMIT", val: "Excessive PAC/PAM dosing causes yellowing (PAC) and elevated water viscosity (PAM); controlled low ratio prevents both" },
      { category: "sensing", param: "TURBIDITY REDUCTION", val: "620 NTU (control) → 42 NTU (optimal) — 93.2% removal after 5 min settling" },
      { category: "sensing", param: "INTERFACE DROP & FLOC SIZE", val: "9.0 → 3.4 cm (5.6 cm drop vs. 1.4 cm control) · dense 100–500 μm flocs" },
      { category: "materials", param: "SOLIDIFICATION POWDER", val: "Thermally activated calcined-kaolin mineral blend with alkaline & ionic activators (ratio held under NDA)" },
      { category: "materials", param: "SOLIDIFIER FUNCTION", val: "Binds pore water and reinforces compacted macro-flocs to resist resuspension under bottom currents" }
    ],
    comparison: {
      kicker: "03 // HOW WE COMPARE",
      title: "3-Part Optimised System vs. Single Synthetic PAM",
      lead: "Comparing our chitosan–PAC–anionic PAM + mineral solidifier recipe against conventional single-reagent PAM and passive monitoring.",
      headers: {
        metric: "DIMENSION",
        conrad: "DRUNKEAST 3-PART SYSTEM",
        legacy: "SYNTHETIC-ONLY PAM / PASSIVE"
      },
      rows: [
        {
          metric: "Turbidity Removal",
          conrad: "<strong>93.2% (620 → 42 NTU)</strong> <span class=\"tag\">5 MIN LAB</span>",
          legacy: "Passive tracking leaves plumes suspended for weeks"
        },
        {
          metric: "Settling Speed",
          conrad: "<strong>5.6 cm / 5 min Drop</strong> <span class=\"tag\">100–500 μm</span>",
          legacy: "1.4 cm control drop; loose flocs break under shear"
        },
        {
          metric: "Chemical Load",
          conrad: "<strong>Chitosan-Assisted Low Dose</strong> <span class=\"tag\">NO YELLOWING</span>",
          legacy: "High single-reagent dose raises viscosity & residual monomer"
        },
        {
          metric: "35‰ Seawater",
          conrad: "<strong>Validated at 35‰, pH 8.0</strong> <span class=\"tag\">ORDER-TUNED</span>",
          legacy: "Sensitive to salinity, pH, and charge shifts"
        },
        {
          metric: "Unit Cost",
          conrad: "<strong>US$0.24–0.73 / m³ Reagents</strong> <span class=\"tag\">~$1.20 TOTAL</span>",
          legacy: "Larger ship tanks, 35–60 min make-down, higher CapEx"
        },
        {
          metric: "Deposit Stability",
          conrad: "<strong>Mineral Solidifier Blend</strong> <span class=\"tag\">TRADE SECRET</span>",
          legacy: "Resuspends easily under benthic bottom currents"
        }
      ]
    }
  },

  // ── Business Route Content ────────────────────────────────
  biz: {
    kicker: "01 // OPPORTUNITY & POSITIONING",
    title: "Closing the Deep-Sea Plume Treatment Gap",
    lead: "We are the deep-sea plume mitigation innovator providing fast, eco-safe clarity for marine ecosystems amid rising seabed mining threats.",
    
    // Market Sizing TAM / SAM / SOM (aligned with Innovation Brief)
    sizing: {
      kicker: "02 // MARKET SIZING & COMPETITION",
      title: "From Cook Islands Pilots to CCZ Scale",
      lead: "Starting with Cook Islands licence holders (CIC Limited, Moana Minerals, Cobalt Seabed Resources) and expanding across 17 polymetallic-nodule exploration contracts in the Clarion–Clipperton Zone.",
      cards: [
        {
          stage: "SOM // INITIAL COMMERCIALISATION",
          cost: "2–3 Pilots",
          sub: "COOK ISLANDS BEACHHEAD",
          meta: [
            { label: "Targets", value: "CIC, Moana Minerals, CSR" },
            { label: "Secondary", value: "Marine eng. & env. consultants" },
            { label: "Target", value: "First pilot by June 2028" }
          ]
        },
        {
          stage: "SAM // POLYMETALLIC NODULES",
          cost: "17 Contracts",
          sub: "ISA CCZ PMN (17 OF 19)",
          meta: [
            { label: "Core Region", value: "Clarion–Clipperton Zone (CCZ)" },
            { label: "Depth", value: "4,000–6,000 m seabed" },
            { label: "Driver", value: "Permit-timeline procurement" }
          ]
        },
        {
          stage: "TAM // ALL ISA CONTRACTS",
          cost: "3 Mineral Types",
          sub: "GLOBAL SEABED EXPLORATION",
          meta: [
            { label: "Scope", value: "Nodules, sulfides, crusts" },
            { label: "Regulators", value: "ISA & Cook Islands SBMA" },
            { label: "CCZ Market", value: "Low single-digit billions" }
          ]
        },
        {
          stage: "OPERATOR BENCHMARK // NORI CCZ",
          cost: "US$130–390M / yr",
          sub: "ENV. BUDGET PER OPERATOR",
          meta: [
            { label: "Annual Opex", value: "~US$2.6B (10.5 Mt × $243.6/wmt)" },
            { label: "Env. Share", value: "5–15% of total opex" },
            { label: "Demand", value: "IEA: 4× minerals by 2040" }
          ]
        }
      ]
    },

    // Global Seabed Exploration Pipeline (31 ISA contracts + 3 Cook Islands licences)
    pipeline: {
      kicker: "03 // ADDRESSABLE CONCESSION PIPELINE",
      title: "Global Seabed Contract Opportunities",
      lead: "31 active ISA exploration contracts across 3 mineral categories (19 polymetallic nodules incl. 17 in the CCZ, 8 sulfides, 4 crusts) plus 3 Cook Islands SBMA licences — 22 nodule opportunities total.",
      regions: [
        { id: "ccz", lat: 13, lng: -135, jurisdiction: "ISA exploration contracts", resource: "Polymetallic nodules", name: "Clarion-Clipperton Zone (CCZ)", count: "17 Contracts", match: "★★★★★", actors: "TMC/NORI (Nauru), TOML (Tonga), GSR (Belgium), UKSR (UK), China Minmetals, DORD (Japan), BGR (Germany)" },
        { id: "cook", lat: -21, lng: -160, jurisdiction: "Cook Islands SBMA licences", resource: "Polymetallic nodules", name: "Cook Islands Sovereign EEZ", count: "3 Licences", match: "★★★★★", actors: "CIC Limited (211,545 km²), Moana Minerals (23,630 km²), Cobalt Seabed Resources (19,479 km²)" },
        { id: "cioc", lat: -10, lng: 75, jurisdiction: "ISA exploration contract", resource: "Polymetallic nodules", name: "Central Indian Ocean Basin", count: "1 Contract", match: "★★★★★", actors: "Government of India (Polymetallic Nodules)" },
        { id: "wpb", lat: 15, lng: 160, jurisdiction: "ISA exploration contract", resource: "Polymetallic nodules", name: "Western Pacific Basin", count: "1 Contract", match: "★★★★★", actors: "Beijing Pioneer Hi-Tech Development Corporation (China)" },
        { id: "ior", lat: -25, lng: 68, jurisdiction: "ISA exploration contracts", resource: "Polymetallic sulfides", name: "Indian Ocean Ridges", count: "5 Contracts", match: "★★★", actors: "China (COMRA), South Korea, Germany (BGR), India (Polymetallic Sulfides)" },
        { id: "mar", lat: 26, lng: -45, jurisdiction: "ISA exploration contracts", resource: "Polymetallic sulfides", name: "Mid-Atlantic Ridge", count: "3 Contracts", match: "★★★", actors: "Russia (Yuzhmorgeologiya), France (Ifremer), Poland (Polymetallic Sulfides)" },
        { id: "wps", lat: 20, lng: 150, jurisdiction: "ISA exploration contracts", resource: "Cobalt-rich crusts", name: "Western Pacific Seamounts", count: "4 Contracts", match: "★★★", actors: "Japan (JOGMEC), China (COMRA), Russia, South Korea (Cobalt-Rich Crusts)" }
      ]
    }
  },

  // ── About Route Content ───────────────────────────────────
  about: {
    heroKicker: "WHO WE ARE // DRUNKEAST",
    heroTitle: "Driven by Curiosity. Built for the Ocean.",
    heroLead: "A five-person student team building bio-based plume mitigation for responsible deep-sea engineering.",
    
    // Interactive Acronym Board (D-R-U-N-K-E-A-S-T)
    acronymTitle: "The Principles That Guide Our Mission",
    acronymSubtitle: "Deep-sea Responsibility, Understanding Nature & Knowledge, Engineering Advancement, Sustainability & Transformation.",
    acronym: [
      {
        letter: "D",
        word: "Deep-sea",
        principle: "Investigating the mysteries, extreme pressures, and environmental challenges of the deep ocean.",
        image: "{{media.aboutExploration}}"
      },
      {
        letter: "R",
        word: "Responsibility",
        principle: "Acting as stewards of fragile abyssal ecosystems through accountable innovation.",
        image: "{{media.aboutRestoration}}"
      },
      {
        letter: "U",
        word: "Understanding",
        principle: "Deepening scientific insight through research, experimentation, and critical thinking.",
        image: "{{media.aboutUncertainty}}"
      },
      {
        letter: "N",
        word: "Nature",
        principle: "Designing bio-based solutions inspired by and aligned with natural marine systems.",
        image: "{{media.aboutNavigation}}"
      },
      {
        letter: "K",
        word: "Knowledge",
        principle: "Turning research and evidence into informed decisions.",
        image: "{{media.aboutKnowledge}}"
      },
      {
        letter: "E",
        word: "Engineering",
        principle: "Building practical, closed-loop hardware and dosing systems for real-world subsea deployment.",
        image: "{{media.aboutProtection}}"
      },
      {
        letter: "A",
        word: "Advancement",
        principle: "Pushing forward marine science and mitigation performance with rigorous iteration.",
        image: "{{media.aboutAdaptation}}"
      },
      {
        letter: "S",
        word: "Sustainability",
        principle: "Balancing technological progress with long-term environmental responsibility.",
        image: "{{media.aboutSustainability}}"
      },
      {
        letter: "T",
        word: "Transformation",
        principle: "Transforming how deep-sea operations manage sediment plumes to protect ocean futures.",
        image: "{{media.aboutTechnology}}"
      }
    ],

    // Mission Statement & Founding Team
    mission: "We believe innovation should go hand in hand with environmental responsibility. Our mission is to build practical, science-based tools for deep-sea challenges, pairing engineering with sustainability so ocean exploration and environmental protection can move forward together.",
    teamStory: "DrunkEast started from conversations between Wanjing and her parents, who have worked in maritime shipping and commercial logistics for over 20 years, alongside 2025 headlines around US efforts to speed up deep-sea mining. Seeing the tension between critical mineral demand, ISA governance, and fragile marine biodiversity, Wanjing brought together four teammates. Founded around UN Sustainable Development Goal 9 (Industry, Innovation and Infrastructure) and Goal 14 (Life Below Water), our five-person team is working to make deep-sea extraction less harmful through bioflocculation.",
    teamMembers: [
      { name: "Wanjing", role: "CEO", focus: "Strategy and communication" },
      { name: "William", role: "CTO", focus: "Bioengineering research and flocculation development" },
      { name: "Clara", role: "CESO", focus: "Marine biodiversity and ecological compatibility" },
      { name: "Alice", role: "CPO", focus: "Product design, 3D modelling and material testing" },
      { name: "Elaine", role: "CMO / CRO", focus: "Market research and commercial strategy" }
    ],

    // Contact Directory
    contact: {
      kicker: "02 // GET IN TOUCH",
      title: "Direct Inquiries",
      lead: "Have a question, an idea, or an opportunity to collaborate? We would love to hear from you. We welcome conversations with fellow innovators, ocean researchers, and mining concession operators.",
      email: "teamdrunkeast@gmail.com",
      company: "DRUNKEAST"
    }
  }
};
