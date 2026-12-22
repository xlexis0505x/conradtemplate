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
    heroLead: "DrunkEast combines chitosan, polyaluminum chloride (PAC), and anionic polyacrylamide (PAM) with an active mineral solidification powder to settle deep-sea mining plumes — cutting turbidity 93.2% in 5 minutes.",
    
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
        sub: "Chitosan + PAC + anionic PAM + 20% solidifier"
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

    // Interactive Scrubber Steps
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
    lead: "Three-reagent flocculation plus 20% active mineral solidification powder, validated in 35‰ simulated seawater (pH 8.0 ± 0.2).",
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
        title: "Crawler-Released Chitosan–PAC–Anionic PAM System",
        tag: "CHITOSAN · PAC · ANIONIC PAM · 20% SOLIDIFIER // 35‰ SEAWATER"
      },
      {
        schematic: "chassis",
        image: "{{media.flocculation}}",
        badge: "CHEMISTRY // OPTIMAL RECIPE",
        title: "0.5 mL CHITOSAN + 1.0 mL PAC + 1.0 mL PAM",
        tag: "PER 200 mL OF 2.0 g/L KAOLIN (0.40 g DRY)"
      },
      {
        schematic: "dosing",
        image: "{{media.manifold}}",
        badge: "DOSAGE ORDER // 300 RPM MIX",
        title: "SIMULTANEOUS ORDERED DOSING",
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
        badge: "SOLIDIFICATION // DEC 21 REPORT",
        title: "20% ACTIVE MINERAL SOLIDIFICATION POWDER",
        tag: "85% CALCINED KAOLIN · 10% MgO · 5% CaCl₂"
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
      { category: "chassis", param: "FLOCCULATION FORMULA", val: "Chitosan (0.5%) + Polyaluminum Chloride (PAC, 10 mg/mL) + Anionic PAM (25 mg/mL)" },
      { category: "chassis", param: "OPTIMAL DOSAGE (200 mL)", val: "0.5 mL chitosan (12.5 mg/L) + 1.0 mL PAC (50 mg/L) + 1.0 mL anionic PAM (125 mg/L)" },
      { category: "chassis", param: "TEST BASELINE", val: "2.0 g/L kaolin (0.40 g / 200 mL) in 35‰ simulated seawater, pH 8.0 ± 0.2 (plus 7 L tank scale-up)" },
      { category: "dosing", param: "MIXING & ADDITION ORDER", val: "{{metrics.mixingSchedule}}" },
      { category: "dosing", param: "OVERDOSING LIMIT", val: "2.0–3.0 mL PAC/PAM causes yellowing (excess PAC) & elevated viscosity (excess PAM)" },
      { category: "sensing", param: "TURBIDITY REDUCTION", val: "620 NTU (control) → 42 NTU (optimal) — 93.2% removal after 5 min settling" },
      { category: "sensing", param: "INTERFACE DROP & FLOC SIZE", val: "9.0 → 3.4 cm (5.6 cm drop vs. 1.4 cm control) · dense 100–500 μm flocs" },
      { category: "materials", param: "SOLIDIFICATION POWDER", val: "85% 200-mesh calcined kaolin (600 °C, 1 h) + 10% light-burned MgO + 5% CaCl₂" },
      { category: "materials", param: "OPTIMAL SOLIDIFIER DOSE", val: "20% mass ratio to dry kaolin (80 mg / 200 mL; tested at 0%, 10%, 20%, 30%)" },
      { category: "interfaces", param: "COST MODEL", val: "{{metrics.unitCost}} · Aligned with SBMA G09, ISA EIA & UN SDG 14" }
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
          conrad: "<strong>20% Mineral Solidifier</strong> <span class=\"tag\">KAOLIN / MgO / CaCl₂</span>",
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

    // PESTLE Matrix
    pestle: {
      kicker: "04 // PESTLE ANALYSIS",
      title: "Policy, Market & Ocean Context",
      lead: "Key forces shaping deep-sea plume control today.",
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
            "Operators pay; env teams use; regulators set rules"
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

    // 22 Contract Concession Pipeline
    pipeline: {
      kicker: "03 // ADDRESSABLE CONCESSION PIPELINE",
      title: "22 Global Seabed Contract Opportunities",
      lead: "22 identifiable contract-level opportunities across the International Seabed Authority and sovereign Pacific exclusive economic zones.",
      regions: [
        { id: "ccz", lat: 13, lng: -135, jurisdiction: "ISA exploration contracts", resource: "Polymetallic nodules", name: "Clarion-Clipperton Zone (CCZ)", count: "17 Contracts", match: "★★★★★", actors: "TMC/NORI (Nauru), TOML (Tonga), GSR (Belgium), UKSR (UK), China Minmetals, DORD (Japan), BGR (Germany)" },
        { id: "cook", lat: -21, lng: -160, jurisdiction: "Cook Islands SBMA licences", resource: "Polymetallic nodules", name: "Cook Islands Sovereign EEZ", count: "3 Licences", match: "★★★★★", actors: "CIC Limited (211,545 km²), Moana Minerals (23,630 km²), Cobalt Seabed Resources (19,479 km²)" },
        { id: "cioc", lat: -10, lng: 75, jurisdiction: "ISA exploration contract", resource: "Polymetallic nodules", name: "Central Indian Ocean Basin", count: "1 Contract", match: "★★★★★", actors: "Government of India (Polymetallic Nodules)" },
        { id: "wpb", lat: 15, lng: 160, jurisdiction: "ISA exploration contract", resource: "Polymetallic nodules", name: "Western Pacific Basin", count: "1 Contract", match: "★★★★★", actors: "Beijing Pioneer Hi-Tech Development Corporation (China)" },
        { id: "ior", lat: -25, lng: 68, jurisdiction: "ISA exploration contracts", resource: "Polymetallic sulfides", name: "Indian Ocean Ridges", count: "5 Contracts", match: "★★★", actors: "China (COMRA), South Korea, Germany (BGR), India (Polymetallic Sulfides)" },
        { id: "mar", lat: 26, lng: -45, jurisdiction: "ISA exploration contracts", resource: "Polymetallic sulfides", name: "Mid-Atlantic Ridge", count: "3 Contracts", match: "★★★", actors: "Russia (Yuzhmorgeologiya), France (Ifremer), Poland (Polymetallic Sulfides)" },
        { id: "wps", lat: 20, lng: 150, jurisdiction: "ISA exploration contracts", resource: "Cobalt-rich crusts", name: "Western Pacific Seamounts", count: "4 Contracts", match: "★★★", actors: "Japan (JOGMEC), China (COMRA), Russia, South Korea (Cobalt-Rich Crusts)" }
      ]
    },

    // 16 ISA Contractors
    contractors: [
      { id: "01", country: "Nauru", entity: "Nauru Ocean Resources Inc. (NORI)", type: "Commercial (TMC)", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "02", country: "Tonga", entity: "Tonga Offshore Mining Ltd. (TOML)", type: "Commercial (TMC)", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "03", country: "Belgium", entity: "Global Sea Mineral Resources (GSR)", type: "Commercial (DEME)", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "04", country: "United Kingdom", entity: "UK Seabed Resources (UKSR)", type: "Commercial", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "05", country: "China", entity: "China Minmetals Corporation", type: "State-Owned Enterprise", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "06", country: "Japan", entity: "Deep Ocean Resources Development (DORD)", type: "Commercial Consortium", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "07", country: "Singapore", entity: "Ocean Mineral Singapore (OMS)", type: "Commercial", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "08", country: "Kiribati", entity: "Marawa Research and Exploration", type: "State-Sponsored Entity", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "09", country: "Jamaica", entity: "Blue Minerals Jamaica", type: "Commercial", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "10", country: "Cook Islands", entity: "Cook Islands Investment Corp. (CIIC)", type: "State Investment Agency", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "11", country: "China", entity: "China Ocean Mineral Resources R&D (COMRA)", type: "National Association", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "12", country: "Germany", entity: "Federal Institute for Geosciences (BGR)", type: "Government Research", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "13", country: "France", entity: "Ifremer", type: "National Ocean Institute", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "14", country: "South Korea", entity: "Government of the Republic of Korea", type: "Sovereign State", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "15", country: "Russia", entity: "JSC Yuzhmorgeologiya", type: "State Enterprise", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" },
      { id: "16", country: "Multi-State", entity: "Interoceanmetal Joint Org. (IOM)", type: "Intergovernmental Consortium", area: "Clarion-Clipperton Zone", mineral: "Polymetallic Nodules", match: "★★★★★" }
    ],

    // References (APA 7th Edition)
    references: [
      "[1] Cook Islands Seabed Minerals Authority. (n.d.). Exploration licence holders. SBMA Registry.",
      "[2] Cook Islands Seabed Minerals Authority, & National Environment Service. (2024). G09: Environmental management and monitoring plans. SBMA Guidelines.",
      "[3] International Seabed Authority. (n.d.). Exploration contracts. ISA Official Registry.",
      "[4] Gazis, I.-Z., de Stigter, H., Mohrmann, J., et al. (2025). Monitoring benthic plumes, sediment redeposition and seafloor imprints caused by deep-sea polymetallic nodule mining. Nature Communications, 16, Article 1229. DOI: 10.1038/s41467-025-56311-0.",
      "[5] Adams, E. E., et al. (2021). Extent of impact of deep-sea nodule mining midwater plumes is influenced by sediment loading, turbulence and thresholds. Communications Earth & Environment, 2, Article 148. DOI: 10.1038/s43247-021-00213-8.",
      "[6] Nature. (2025). Long-term impact and biological recovery in a deep-sea mining track. Nature Publishing Group."
    ]
  },

  // ── About Route Content ───────────────────────────────────
  about: {
    heroKicker: "WHO WE ARE // DRUNKEAST",
    heroTitle: "Driven by Curiosity. Built for the Ocean.",
    heroLead: "A five-person student team building bio-based plume mitigation for responsible deep-sea engineering.",
    
    // Interactive Acronym Board (D-R-U-N-K-E-A-S-T)
    acronymTitle: "The Principles That Guide Our Mission",
    acronymSubtitle: "Each letter in DRUNKEAST defines our technological and environmental ethos.",
    acronym: [
      {
        letter: "D",
        word: "Deep-Sea Exploration",
        principle: "Investigating the mysteries and challenges of the deep ocean.",
        image: "{{media.aboutExploration}}"
      },
      {
        letter: "R",
        word: "Restoration",
        principle: "Developing solutions that support the recovery of marine environments.",
        image: "{{media.aboutRestoration}}"
      },
      {
        letter: "U",
        word: "Uncertainty",
        principle: "Embracing the unknown through research, experimentation, and critical thinking.",
        image: "{{media.aboutUncertainty}}"
      },
      {
        letter: "N",
        word: "Navigation",
        principle: "Finding pathways through complex scientific and environmental challenges.",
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
        word: "Environmental Protection",
        principle: "Prioritising the health and resilience of marine ecosystems.",
        image: "{{media.aboutProtection}}"
      },
      {
        letter: "A",
        word: "Adaptation",
        principle: "Responding to changing conditions with flexible, innovative solutions.",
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
        word: "Technology",
        principle: "Applying science and engineering to tackle real-world problems.",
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
