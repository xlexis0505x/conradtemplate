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
    heroLead: "DrunkEast mixes chitosan, plant starch, and bentonite into a bio-based crawler treatment that settles seabed mining plumes faster.",
    
    // Stats Bar (Directly below video)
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

    // 7 Core Subsystem Bento Cards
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

    // Interactive Scrubber Steps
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
    kicker: "02 // FORMULATION & PROTOCOL",
    title: "Bio-Flocculant & Crawler Release",
    lead: "Chitosan, plant starch, and bentonite formulated for 35 ppt seawater.",
    tabs: [
      { filter: "all", label: "ALL" },
      { filter: "chassis", label: "FORMULATION" },
      { filter: "dosing", label: "DOSAGE & MIXING" },
      { filter: "sensing", label: "SETTLING & TURBIDITY" },
      { filter: "materials", label: "SALINITY & SAFETY" },
      { filter: "interfaces", label: "CRAWLER RELEASE" }
    ],
    schematics: [
      {
        schematic: "all",
        image: "{{media.collector}}",
        badge: "OVERVIEW // THREE-PART MIX",
        title: "Crawler-Released Bio-Flocculant Formulation",
        tag: "CHITOSAN · PLANT STARCH · BENTONITE // 35 PPT SEAWATER"
      },
      {
        schematic: "chassis",
        image: "{{media.flocculation}}",
        badge: "CHEMISTRY // THREE MATERIALS",
        title: "CHITOSAN, PLANT STARCH & BENTONITE MATRIX",
        tag: "1.0 G DRY SEDIMENT/L // 3–4 REPLICATES"
      },
      {
        schematic: "dosing",
        image: "{{media.manifold}}",
        badge: "DOSAGE SWEEP // JAR-TEST MATRIX",
        title: "RATIO TUNING & RAPID MIXING",
        tag: "{{metrics.chitosanRange}} CHITOSAN · {{metrics.starchRange}} STARCH · {{metrics.bentoniteRange}}"
      },
      {
        schematic: "sensing",
        image: "{{media.adcp}}",
        badge: "BENCH METRICS // SETTLING",
        title: "TURBIDITY, SUSPENDED SOLIDS & SETTLING SPEED",
        tag: "MEASURED VS. UNTREATED CONTROL"
      },
      {
        schematic: "materials",
        image: "{{media.pressureVessel}}",
        badge: "SALINITY & SAFETY // 0–35 PPT",
        title: "BIO-BASED INGREDIENTS & SALINITY SWEEP",
        tag: "NO SYNTHETIC ACRYLAMIDE MONOMERS"
      },
      {
        schematic: "interfaces",
        image: "{{media.telemetry}}",
        badge: "DEPLOYMENT // CRAWLER FIT",
        title: "DIRECT CRAWLER RELEASE & EMMP REPORTING",
        tag: "BUILT FOR SBMA G09 & ISA REVIEWS"
      }
    ],
    specs: [
      { category: "chassis", param: "THREE-PART FORMULA", val: "Chitosan + Gelatinised Plant Starch + Natural Bentonite Clay" },
      { category: "chassis", param: "TEST BASELINE", val: "{{metrics.sedimentLoad}} dry sediment in 35 ppt artificial seawater (3–4 replicates)" },
      { category: "dosing", param: "DOSAGE SWEEP", val: "Chitosan {{metrics.chitosanRange}} · Starch {{metrics.starchRange}} · Bentonite {{metrics.bentoniteRange}}" },
      { category: "dosing", param: "MIXING PROTOCOL", val: "{{metrics.mixingSchedule}}" },
      { category: "sensing", param: "TURBIDITY & SOLIDS", val: "{{metrics.turbidityReduction}} (measured vs. untreated control)" },
      { category: "sensing", param: "SETTLING SPEED & TIME", val: "{{metrics.settlingVelocity}} · {{metrics.settlingTime}}" },
      { category: "materials", param: "SALINITY SWEEP", val: "{{metrics.salinitySweep}} (treated vs. untreated)" },
      { category: "materials", param: "SAFETY PROFILE", val: "Bio-derived polymers & natural clay — no synthetic acrylamide" },
      { category: "interfaces", param: "CRAWLER RELEASE", val: "Direct dosing into mining crawler discharge wake" },
      { category: "interfaces", param: "COST & COMPLIANCE", val: "{{metrics.unitCost}} · Aligned with SBMA G09 & ISA reviews" }
    ],
    comparison: {
      kicker: "03 // HOW WE COMPARE",
      title: "Bio-Flocculant vs. Synthetic PAM",
      lead: "Comparing our three-part bio mix against industrial PAM (SNF, Buckman, Fumiao, Baomo, Jianghai).",
      headers: {
        metric: "DIMENSION",
        conrad: "DRUNKEAST BIO-FLOCCULANT",
        legacy: "SYNTHETIC PAM / PASSIVE"
      },
      rows: [
        {
          metric: "Toxicity Risk",
          conrad: "<strong>Bio-Derived + Natural Clay</strong> <span class=\"tag\">NO ACRYLAMIDE</span>",
          legacy: "Toxic acrylamide monomer risk (<=0.1% limit)"
        },
        {
          metric: "35 ppt Seawater",
          conrad: "<strong>35 ppt Seawater Formula</strong> <span class=\"tag\">0–35 PPT SWEEP</span>",
          legacy: "Sensitive to pH, salt, and charge shifts"
        },
        {
          metric: "Dosing Setup",
          conrad: "<strong>3-Cartridge Crawler Feed</strong> <span class=\"tag\">DROP-IN UNIT</span>",
          legacy: "35–60 min powder mixing + dedicated skids"
        },
        {
          metric: "Plume Control",
          conrad: "<strong>Active In-Plume Settling</strong> <span class=\"tag\">3-PART MIX</span>",
          legacy: "Passive buoys only track drift (-37% fauna)"
        },
        {
          metric: "Cost Profile",
          conrad: "<strong>Natural Feedstocks</strong> <span class=\"tag\">MODEL IN PROGRESS</span>",
          legacy: "~13k–50k+ RMB/ton + corrosion-resistant skids"
        },
        {
          metric: "Compliance Fit",
          conrad: "<strong>SBMA G09 &amp; ISA Ready</strong> <span class=\"tag\">SETTLING + TURBIDITY</span>",
          legacy: "Residual polymer monitoring &amp; gel-buildup risk"
        }
      ]
    }
  },

  // ── Business Route Content ────────────────────────────────
  biz: {
    kicker: "01 // MARKET & VALUE",
    title: "Built for Seabed Plume Rules",
    lead: "Helping mining operators hit plume limits and permit targets without slowing operations.",
    
    // Market Sizing TAM / SAM / SOM
    sizing: {
      kicker: "02 // MARKET SIZING",
      title: "Cook Islands to Global Scale",
      lead: "Start with Cook Islands pilot trials, then expand across ISA nodule concessions.",
      cards: [
        {
          stage: "INITIAL SOM // 3-YEAR PILOT",
          cost: "$100k – $300k",
          sub: "1 PILOT RESEARCH CONTRACT",
          meta: [
            { label: "Target", value: "CIC / Moana / CSR" },
            { label: "Scope", value: "Plume model & pilot skid" },
            { label: "Goal", value: "SBMA G09 baseline" }
          ]
        },
        {
          stage: "INITIAL SAM // COOK ISLANDS",
          cost: "$600k – $1.8M",
          sub: "3 LICENSED OPERATORS",
          meta: [
            { label: "Holders", value: "CIC, Moana Minerals, CSR" },
            { label: "Area", value: "254,654 km² EEZ" },
            { label: "Budget", value: "$200k–$600k / operator" }
          ]
        },
        {
          stage: "PRELIMINARY TAM // 22 CONTRACTS",
          cost: "$4.4M – $13.2M",
          sub: "3-YEAR PROJECT SPEND",
          meta: [
            { label: "Base", value: "19 ISA + 3 Cook Islands" },
            { label: "Unit Spend", value: "$200k–$600k / 3 yrs" },
            { label: "Status", value: "Illustrative; pending validation" }
          ]
        },
        {
          stage: "INDUSTRY TAM // 2026 – 2034",
          cost: "$6.18B → $65.56B",
          sub: "34.3% CAGR · CRITICAL MINERALS",
          meta: [
            { label: "Metals", value: "Ni, Co, Cu, Mn" },
            { label: "Buyers", value: "Operators & marine contractors" },
            { label: "Driver", value: "IEA: demand doubles by 2040" }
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
