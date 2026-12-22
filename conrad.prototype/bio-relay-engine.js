import * as THREE from "./assets/js/lib/three.module.js";
import { GLTFLoader } from "./assets/js/lib/GLTFLoader.js";
import { DRACOLoader } from "./assets/js/lib/DRACOLoader.js";

/**
 * BioRelayScene — Real-Time 120 FPS WebGL Flocculation Engine (Cinema v2 Physics Edition)
 *
 * Scientifically accurate 4-stage hierarchical choreography (36 platelets -> 12 micro-flocs -> 4 clumps -> 1 macro-floc):
 *   Stage 01 (0.00–0.25): Chitosan (0.5%) cationic beaded chains dock on negatively charged hexagonal kaolin
 *                         platelets (−2 -> −1), partially neutralising charge & forming 12 loose micro-flocs.
 *   Stage 02 (0.25–0.50): PAC (10 mg/mL) golden-amber ions (+++) aggressively neutralise remaining charge
 *                         (−1 -> 0, coral halos extinguish with amber pulse rings) -> 4 tight dense micro-clumps.
 *   Stage 03 (0.50–0.75): Anionic PAM (25 mg/mL) long wavy non-spiral pearl-white polymer chains stretch
 *                         between neighboring micro-clumps, pulling all 4 into 1 heavy macro-floc & expelling pore water.
 *   Stage 04 (0.75–1.00): 20% active mineral solidification powder (calcined kaolin / MgO / CaCl₂) reinforces
 *                         the compacted macro-floc as it plunges onto the abyssal seabed and resists bottom currents.
 */
export class BioRelayScene {
  constructor(canvas) {
    this.canvas = canvas;
    this.disposed = false;
    this.paused = false;
    this.progress = 0;
    this.smoothProgress = 0;
    this.uArr = [0, 0, 0, 0];
    this.width = window.innerWidth;
    this.height = window.innerHeight;
    this.clock = new THREE.Clock();

    const env = window.Conrad && window.Conrad.env;
    this.isCoarse = env ? env.isCoarsePointer() : !!(window.matchMedia && window.matchMedia("(pointer: coarse)").matches);
    this.maxPixelRatio = this.isCoarse ? 1.5 : 2;

    // Renderer
    this.renderer = new THREE.WebGLRenderer({
      canvas: this.canvas,
      antialias: true,
      alpha: false,
      powerPreference: "high-performance",
    });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.maxPixelRatio));
    this.renderer.setSize(this.width, this.height, false);
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.18;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.setClearColor(0x030811, 1);

    // Scene & Abyssal Depth Fog
    this.scene = new THREE.Scene();
    this.scene.fog = new THREE.FogExp2(0x040b16, 0.125);

    this.camera = new THREE.PerspectiveCamera(40, this.width / Math.max(1, this.height), 0.08, 40);
    this.camera.position.set(0.18, 0.18, 3.05);
    this.lookTarget = new THREE.Vector3(-0.22, 0.0, 0.0);

    // Soft-box PMREM environment + 3-point abyssal museum lighting rig
    this._buildStudioEnvironment();
    this._buildLighting();

    // Master simulation group shifted right so left editorial HUD stays 100% unobstructed
    this.simGroup = new THREE.Group();
    this.simGroup.position.set(0.50, 0.06, 0.0);
    this.scene.add(this.simGroup);

    // Pre-allocated scratch math objects (ZERO per-frame heap allocations)
    this.dummy = new THREE.Object3D();
    this._vA = new THREE.Vector3();
    this._vB = new THREE.Vector3();
    this._vC = new THREE.Vector3();
    this._vD = new THREE.Vector3();
    this._vT = new THREE.Vector3();
    this._vN = new THREE.Vector3();
    this._vBi = new THREE.Vector3();
    this._vAxis = new THREE.Vector3();
    this._vNorm = new THREE.Vector3();
    this._vAnchor = new THREE.Vector3();
    this._vCamRight = new THREE.Vector3();
    this._vCamUp = new THREE.Vector3();
    this._cTmp = new THREE.Color();
    this._cCoral = new THREE.Color(0xff422e);
    this._cTeal = new THREE.Color(0x4cb0c8);
    this._cCyan = new THREE.Color(0x14d4ff);
    this._cAmber = new THREE.Color(0xff8c1a);

    // Shared procedural CanvasTextures for crisp charge glyphs & electrostatic halos
    this.texMinus = this._makeGlyphTexture("−", "#ff5240", "rgba(255,66,46,0.22)");
    this.texPlus = this._makeGlyphTexture("+", "#14dcff", "rgba(20,210,255,0.22)");
    this.texTriplePlus = this._makeGlyphTexture("+++", "#ff9d2e", "rgba(255,140,26,0.22)", 256, 128);
    this.texHalo = this._makeRadialGlowTexture();

    // Build all scene layers deterministically
    this._buildAbyssalBackdrop();
    this._buildMarineSnow();
    this._buildHierarchy();
    this._buildKaolinPlatelets();
    this._buildChargeHalosAndGlyphs();
    this._buildPulseRings();
    this._buildChitosanChains();
    this._buildPACIons();
    this._buildAnionicPAMBridges();
    this._buildSolidificationPowder();
    this._buildExpelledWater();
    this._buildCurrentStreamlines();
    this._buildFallbackSeafloor();

    // Load Blender-authored Draco GLBs (hex_clay.glb, seabed.glb, labels.glb)
    this.calloutItems = [];
    this._loadBlenderAssets();

    // Pre-allocate tube cross-section trig table
    this.setSize(this.width, this.height);
    this._warmupShaders();

    this._animate = this._animate.bind(this);
    this.rafId = requestAnimationFrame(this._animate);
  }

  // ── Deterministic PRNG & Easing ─────────────────────────────────────────────
  _rand(seed) {
    const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
    return x - Math.floor(x);
  }

  _smoothstep(e0, e1, x) {
    const t = Math.max(0, Math.min(1, (x - e0) / Math.max(1e-5, e1 - e0)));
    return t * t * (3 - 2 * t);
  }

  _lerp(a, b, t) {
    return a + (b - a) * t;
  }

  // ── Procedural Studio / Abyssal Environment & Lighting ──────────────────────
  _buildStudioEnvironment() {
    const envScene = new THREE.Scene();
    const wallMat = (r, g, b) =>
      new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), side: THREE.BackSide });
    const room = new THREE.Mesh(
      new THREE.BoxGeometry(12, 8, 12),
      [
        wallMat(0.05, 0.11, 0.18),
        wallMat(0.05, 0.11, 0.18),
        wallMat(0.14, 0.28, 0.42),
        wallMat(0.02, 0.04, 0.08),
        wallMat(0.04, 0.09, 0.15),
        wallMat(0.04, 0.09, 0.15),
      ]
    );
    envScene.add(room);

    const panels = [];
    const addPanel = (w, h, col, pos) => {
      const geo = new THREE.PlaneGeometry(w, h);
      const mat = new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide });
      const m = new THREE.Mesh(geo, mat);
      m.position.set(pos[0], pos[1], pos[2]);
      m.lookAt(0, 0, 0);
      envScene.add(m);
      panels.push(m);
    };
    addPanel(4.5, 2.8, new THREE.Color(4.0, 3.6, 3.1), [2.8, 3.4, 2.6]);   // warm key soft-box
    addPanel(3.5, 2.2, new THREE.Color(1.4, 2.8, 4.0), [-3.2, 2.0, 2.0]);  // cool ocean fill
    addPanel(5.0, 1.8, new THREE.Color(2.2, 3.6, 4.8), [0.0, 2.4, -3.5]);  // caustic rim strip

    const pmrem = new THREE.PMREMGenerator(this.renderer);
    pmrem.compileEquirectangularShader();
    this._envRT = pmrem.fromScene(envScene, 0.04);
    this.scene.environment = this._envRT.texture;
    pmrem.dispose();

    // Dispose temp soft-box scene immediately
    room.geometry.dispose();
    room.material.forEach((m) => m.dispose());
    panels.forEach((p) => {
      p.geometry.dispose();
      p.material.dispose();
    });
  }

  _buildLighting() {
    this.scene.add(new THREE.HemisphereLight(0xcbe8ff, 0x0b192c, 0.92));

    // Warm mineral key light (glints cleanly off beveled hexagonal kaolin facets)
    this.keyLight = new THREE.DirectionalLight(0xfff1dc, 2.35);
    this.keyLight.position.set(2.8, 3.6, 3.2);
    this.scene.add(this.keyLight);

    // Cool subsea fill
    this.fillLight = new THREE.DirectionalLight(0x7cc8f5, 0.95);
    this.fillLight.position.set(-2.8, 1.2, 2.6);
    this.scene.add(this.fillLight);

    // Crisp rim backlight to separate pearl-white PAM chains & mineral edges from dark water
    this.rimLight = new THREE.DirectionalLight(0xbde6ff, 1.35);
    this.rimLight.position.set(-0.8, 2.4, -3.0);
    this.scene.add(this.rimLight);
  }

  _warmupShaders() {
    const rt = new THREE.WebGLRenderTarget(1, 1);
    const prev = this.renderer.getRenderTarget();
    this.renderer.setRenderTarget(rt);
    this.renderer.render(this.scene, this.camera);
    this.renderer.setRenderTarget(prev);
    rt.dispose();
  }

  // ── Shared Procedural Canvas Textures ───────────────────────────────────────
  _makeGlyphTexture(text, color, glowBg, w = 128, h = 128) {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    const ctx = c.getContext("2d");
    const cx = w * 0.5;
    const cy = h * 0.5;
    const r = Math.min(w, h) * 0.44;

    const grad = ctx.createRadialGradient(cx, cy, 2, cx, cy, r);
    grad.addColorStop(0, glowBg);
    grad.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = color;
    ctx.font = `800 ${text.length > 1 ? 66 : 86}px -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.shadowColor = color;
    ctx.shadowBlur = 14;
    ctx.fillText(text, cx, cy + 2);

    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  _makeRadialGlowTexture() {
    const c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    const ctx = c.getContext("2d");
    const g = ctx.createRadialGradient(64, 64, 24, 64, 64, 62);
    g.addColorStop(0.0, "rgba(255,255,255,0.0)");
    g.addColorStop(0.55, "rgba(255,255,255,0.18)");
    g.addColorStop(0.76, "rgba(255,255,255,0.72)");
    g.addColorStop(0.88, "rgba(255,255,255,0.22)");
    g.addColorStop(1.0, "rgba(255,255,255,0.0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 128, 128);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  // ── Backdrop & Marine Snow ──────────────────────────────────────────────────
  _buildAbyssalBackdrop() {
    const geo = new THREE.SphereGeometry(16, 32, 20);
    const pos = geo.attributes.position;
    const cols = new Float32Array(pos.count * 3);
    const top = new THREE.Color(0x0b1f36);
    const mid = new THREE.Color(0x050e1c);
    const bot = new THREE.Color(0x02060d);
    const tmp = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      const y = (pos.getY(i) / 16 + 1) * 0.5;
      if (y > 0.5) tmp.lerpColors(mid, top, (y - 0.5) * 2);
      else tmp.lerpColors(bot, mid, y * 2);
      cols[i * 3] = tmp.r;
      cols[i * 3 + 1] = tmp.g;
      cols[i * 3 + 2] = tmp.b;
    }
    geo.setAttribute("color", new THREE.BufferAttribute(cols, 3));
    const mat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false });
    this.backdrop = new THREE.Mesh(geo, mat);
    this.scene.add(this.backdrop);
  }

  _buildMarineSnow() {
    this.SNOW_COUNT = 180;
    const pos = new Float32Array(this.SNOW_COUNT * 3);
    this.snowData = [];
    for (let i = 0; i < this.SNOW_COUNT; i++) {
      const x = (this._rand(i * 3 + 1) - 0.5) * 6.5;
      const y = (this._rand(i * 3 + 2) - 0.5) * 3.8;
      const z = (this._rand(i * 3 + 3) - 0.5) * 4.5;
      pos[i * 3] = x;
      pos[i * 3 + 1] = y;
      pos[i * 3 + 2] = z;
      this.snowData.push({
        x, y, z,
        speed: 0.025 + this._rand(i * 5 + 1) * 0.045,
        phase: this._rand(i * 7 + 2) * Math.PI * 2,
      });
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    const mat = new THREE.PointsMaterial({
      color: 0x9ec8e8,
      size: 0.014,
      transparent: true,
      opacity: 0.42,
      depthWrite: false,
    });
    this.snowPoints = new THREE.Points(geo, mat);
    this.scene.add(this.snowPoints);
  }

  // ── 1. Hierarchical Layout (4 Clumps -> 12 Micro-Flocs -> 36 Platelets) ────
  // Mirrors scripts/cinema_v2/mechanism/solver.py so web & Blender film share identical science!
  _buildHierarchy() {
    this.CLAY_COUNT = 36;
    this.MICRO_COUNT = 12;
    this.CLUMP_COUNT = 4;

    // 4 well-separated organic clump centers during Stage 02 (clear gaps prove PAM bridges neighboring flocs!)
    this.clumpOpen = [
      new THREE.Vector3(-0.58, 0.30, -0.06),
      new THREE.Vector3(0.50, 0.34, 0.14),
      new THREE.Vector3(-0.46, -0.26, 0.16),
      new THREE.Vector3(0.48, -0.24, -0.10),
    ];
    // Final merged positions when long anionic PAM chains pull all 4 clumps into 1 heavy macro-floc
    this.clumpMerged = [
      new THREE.Vector3(-0.16, 0.13, -0.03),
      new THREE.Vector3(0.16, 0.12, 0.06),
      new THREE.Vector3(-0.14, -0.13, 0.07),
      new THREE.Vector3(0.15, -0.12, -0.05),
    ];
    // Live centers updated every frame (zero allocation)
    this.clumpCenters = Array.from({ length: this.CLUMP_COUNT }, () => new THREE.Vector3());
    this.microCenters = Array.from({ length: this.MICRO_COUNT }, () => new THREE.Vector3());
    this.microCurCenters = Array.from({ length: this.MICRO_COUNT }, () => new THREE.Vector3());

    // Exact 5 kaolin mineral tones from scripts/cinema_v2/mechanism/palette.py
    this.clayPalette = [
      new THREE.Color(0.58, 0.34, 0.16),  // Ochre
      new THREE.Color(0.70, 0.56, 0.39),  // Feldspar
      new THREE.Color(0.38, 0.32, 0.26),  // Ash
      new THREE.Color(0.80, 0.74, 0.60),  // Ivory
      new THREE.Color(0.30, 0.20, 0.13),  // Iron
    ];

    this.clays = [];
    for (let c = 0; c < this.CLUMP_COUNT; c++) {
      for (let mLoc = 0; mLoc < 3; mLoc++) {
        const mIdx = c * 3 + mLoc;
        const mAng = mLoc * ((Math.PI * 2) / 3) + c * 0.45;
        const mOff = new THREE.Vector3(
          0.26 * Math.cos(mAng),
          0.20 * Math.sin(mAng),
          0.11 * Math.sin(mAng * 1.4 + c)
        );
        // Micro-floc center when loose (Stage 01)
        this.microCenters[mIdx].copy(this.clumpOpen[c]).addScaledVector(mOff, 1.35);

        for (let k = 0; k < 3; k++) {
          const id = this.clays.length;
          const kAng = k * ((Math.PI * 2) / 3) + mLoc * 0.8 + c * 0.3;

          // Stage 00/01 start: widely dispersed, repelling kaolin platelets (kept clear of left text pillar)
          const initPos = new THREE.Vector3()
            .copy(this.clumpOpen[c]).multiplyScalar(1.16)
            .addScaledVector(mOff, 1.38)
            .add(new THREE.Vector3(
              0.20 * Math.cos(kAng),
              0.20 * Math.sin(kAng),
              (this._rand(id * 7 + 1) - 0.5) * 0.42
            ));

          // Stage 01 end: 12 loose micro-flocs of 3 platelets each (Chitosan initial binding)
          const microPos = new THREE.Vector3()
            .copy(this.microCenters[mIdx])
            .add(new THREE.Vector3(
              0.105 * Math.cos(kAng),
              0.095 * Math.sin(kAng),
              0.065 * Math.sin(kAng * 1.6)
            ));

          // Stage 02 end: 4 tight dense micro-clump local offsets (PAC aggressive clumping)
          const clumpOffset = new THREE.Vector3()
            .copy(mOff).multiplyScalar(0.38)
            .add(new THREE.Vector3(
              0.092 * Math.cos(kAng + mLoc),
              0.088 * Math.sin(kAng + mLoc * 0.5),
              0.082 * Math.sin(kAng * 1.5 + c)
            ));

          this.clays.push({
            id,
            clump: c,
            micro: mIdx,
            matIdx: id % 5,
            scale: 0.86 + this._rand(id * 11 + 3) * 0.30,
            initPos,
            microPos,
            clumpOffset,
            curPos: initPos.clone(),
            rot0: new THREE.Euler(
              (this._rand(id * 3 + 1) - 0.5) * 1.4,
              (this._rand(id * 3 + 2) - 0.5) * 1.4,
              this._rand(id * 3 + 3) * Math.PI * 2
            ),
            phase: this._rand(id * 19 + 5) * Math.PI * 2,
            // Staggered cancellation waves so it reads like a natural chemical reaction
            chitCancelP: 0.08 + (id % 12) * 0.011,
            pacCancelP: 0.28 + (id % 12) * 0.011,
          });
        }
      }
    }
  }

  // ── 2. Beveled Hexagonal Kaolin Crystal Platelets ───────────────────────────
  _buildKaolinPlatelets() {
    // Immediate clean fallback hex cylinder; seamlessly swapped with Blender hex_clay.glb once loaded
    const geo = new THREE.CylinderGeometry(0.068, 0.064, 0.022, 6, 1);
    const mat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.48,
      metalness: 0.0,
      envMapIntensity: 0.85,
    });
    this.clayMesh = new THREE.InstancedMesh(geo, mat, this.CLAY_COUNT);
    this.clayMesh.renderOrder = 2;
    for (let i = 0; i < this.CLAY_COUNT; i++) {
      this.clayMesh.setColorAt(i, this.clayPalette[this.clays[i].matIdx]);
    }
    if (this.clayMesh.instanceColor) this.clayMesh.instanceColor.needsUpdate = true;
    this.simGroup.add(this.clayMesh);
  }

  // ── 3. Electrostatic Charge Halos & Crisp '−' / '+' / '+++' Sprites ─────────
  _buildChargeHalosAndGlyphs() {
    this.halos = [];
    this.minusSprites = [];
    for (let i = 0; i < this.CLAY_COUNT; i++) {
      const hMat = new THREE.SpriteMaterial({
        map: this.texHalo,
        color: this._cCoral.clone(),
        transparent: true,
        opacity: 0.72,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      });
      const halo = new THREE.Sprite(hMat);
      halo.renderOrder = 4;
      this.simGroup.add(halo);
      this.halos.push({ sprite: halo, mat: hMat });

      const mMat = new THREE.SpriteMaterial({
        map: this.texMinus,
        transparent: true,
        opacity: 0.92,
        depthWrite: false,
        depthTest: false,
      });
      const mSpr = new THREE.Sprite(mMat);
      mSpr.scale.setScalar(0.11);
      mSpr.renderOrder = 6;
      this.simGroup.add(mSpr);
      this.minusSprites.push({ sprite: mSpr, mat: mMat });
    }
  }

  // ── 4. Expanding Neutralisation & Repulsion Flash Rings ─────────────────────
  _buildPulseRings() {
    const geo = new THREE.TorusGeometry(0.088, 0.0045, 8, 28);
    this.rings = [];
    // 12 cyan Chitosan docking flashes + 12 amber PAC neutralisation flashes + 4 coral repulsion pulses
    const total = 28;
    for (let i = 0; i < total; i++) {
      const isRepel = i < 4;
      const isChit = i >= 4 && i < 16;
      const color = isRepel ? this._cCoral : isChit ? this._cCyan : this._cAmber;
      const mat = new THREE.MeshBasicMaterial({
        color,
        transparent: true,
        opacity: 0.0,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.renderOrder = 7;
      mesh.visible = false;
      this.simGroup.add(mesh);

      let targetId = 0;
      let startP = 0.01;
      if (isRepel) {
        targetId = [0, 9, 18, 27][i];
        startP = 0.01 + i * 0.012;
      } else if (isChit) {
        const m = i - 4;
        targetId = m * 3;
        startP = this.clays[targetId].chitCancelP;
      } else {
        const m = i - 16;
        targetId = m * 3 + 1;
        startP = this.clays[targetId].pacCancelP;
      }
      this.rings.push({ mesh, mat, targetId, startP, durP: isRepel ? 0.05 : 0.065 });
    }
  }

  // ── Parallel-Transport Tube Helper (zero GC allocations, zero Frenet snaps) ─
  _initTubeGeometry(segU, segV) {
    const vertCount = (segU + 1) * (segV + 1);
    const positions = new Float32Array(vertCount * 3);
    const normals = new Float32Array(vertCount * 3);
    const indices = [];
    for (let i = 0; i < segU; i++) {
      for (let j = 0; j < segV; j++) {
        const a = i * (segV + 1) + j;
        const b = (i + 1) * (segV + 1) + j;
        const c = (i + 1) * (segV + 1) + (j + 1);
        const d = i * (segV + 1) + (j + 1);
        indices.push(a, d, b, b, d, c);
      }
    }
    const geo = new THREE.BufferGeometry();
    const pAttr = new THREE.BufferAttribute(positions, 3);
    pAttr.setUsage(THREE.DynamicDrawUsage);
    const nAttr = new THREE.BufferAttribute(normals, 3);
    nAttr.setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute("position", pAttr);
    geo.setAttribute("normal", nAttr);
    geo.setIndex(indices);

    if (!this._sinV || this._sinV.length !== segV + 1) {
      this._sinV = new Float32Array(segV + 1);
      this._cosV = new Float32Array(segV + 1);
      for (let j = 0; j <= segV; j++) {
        const a = (j / segV) * Math.PI * 2;
        this._sinV[j] = Math.sin(a);
        this._cosV[j] = -Math.cos(a);
      }
    }
    return geo;
  }

  _updateTubeInPlace(item, radius, visibleFraction = 1.0) {
    const { mesh, curve, segU, segV, prevT, startN } = item;
    const pAttr = mesh.geometry.attributes.position;
    const nAttr = mesh.geometry.attributes.normal;
    const pArr = pAttr.array;
    const nArr = nAttr.array;

    const uMax = Math.max(0.02, Math.min(1.0, visibleFraction));
    curve.getTangent(0, this._vT);
    if (!item.hasFrame) {
      if (Math.abs(this._vT.y) < 0.9) this._vN.set(0, 1, 0).cross(this._vT).normalize();
      else this._vN.set(1, 0, 0).cross(this._vT).normalize();
      startN.copy(this._vN);
      prevT.copy(this._vT);
      item.hasFrame = true;
    } else {
      const dot = Math.max(-1, Math.min(1, prevT.dot(this._vT)));
      if (dot < 0.99995) {
        this._vAxis.crossVectors(prevT, this._vT);
        const axLen = this._vAxis.length();
        if (axLen > 1e-6) {
          this._vAxis.multiplyScalar(1 / axLen);
          startN.applyAxisAngle(this._vAxis, Math.acos(dot));
        }
      }
      startN.addScaledVector(this._vT, -startN.dot(this._vT)).normalize();
      prevT.copy(this._vT);
      this._vN.copy(startN);
    }

    const rT = this._vC;
    for (let i = 0; i <= segU; i++) {
      const u = (i / segU) * uMax;
      curve.getPoint(u, this._vD);
      curve.getTangent(u, rT);
      if (i > 0) {
        const dot = Math.max(-1, Math.min(1, this._vT.dot(rT)));
        if (dot < 0.99995) {
          this._vAxis.crossVectors(this._vT, rT);
          const axLen = this._vAxis.length();
          if (axLen > 1e-6) {
            this._vAxis.multiplyScalar(1 / axLen);
            this._vN.applyAxisAngle(this._vAxis, Math.acos(dot)).normalize();
          }
        }
      }
      this._vT.copy(rT);
      this._vBi.crossVectors(this._vT, this._vN).normalize();
      // Gentle taper at ends of polymer chains
      const endFade = i === 0 || i === segU ? 0.52 : 1.0;
      const rad = radius * endFade;

      const base = i * (segV + 1) * 3;
      for (let j = 0; j <= segV; j++) {
        const s = this._sinV[j];
        const c = this._cosV[j];
        const nx = c * this._vN.x + s * this._vBi.x;
        const ny = c * this._vN.y + s * this._vBi.y;
        const nz = c * this._vN.z + s * this._vBi.z;
        const idx = base + j * 3;
        nArr[idx] = nx;
        nArr[idx + 1] = ny;
        nArr[idx + 2] = nz;
        pArr[idx] = this._vD.x + rad * nx;
        pArr[idx + 1] = this._vD.y + rad * ny;
        pArr[idx + 2] = this._vD.z + rad * nz;
      }
    }
    pAttr.needsUpdate = true;
    nAttr.needsUpdate = true;
  }

  // ── 5. Stage 01: 12 Short Cyan Chitosan Beaded Chains + '+' Glyphs ──────────
  _buildChitosanChains() {
    this.chitMat = new THREE.MeshPhysicalMaterial({
      color: 0x05a8ff,
      emissive: 0x0272b8,
      emissiveIntensity: 0.45,
      roughness: 0.14,
      metalness: 0.02,
      clearcoat: 0.80,
      clearcoatRoughness: 0.10,
      transparent: true,
      opacity: 0.0,
    });
    this.chitBeadGeo = new THREE.SphereGeometry(0.0155, 10, 10);
    this.chitBeadMat = new THREE.MeshPhysicalMaterial({
      color: 0x3ae0ff,
      emissive: 0x089fd6,
      emissiveIntensity: 0.72,
      roughness: 0.10,
      clearcoat: 0.88,
      clearcoatRoughness: 0.08,
      transparent: true,
      opacity: 0.0,
    });
    this.chitBeadMesh = new THREE.InstancedMesh(this.chitBeadGeo, this.chitBeadMat, this.MICRO_COUNT * 4);
    this.chitBeadMesh.renderOrder = 3;
    this.simGroup.add(this.chitBeadMesh);

    this.chitChains = [];
    this.chitPlusSprites = [];
    for (let m = 0; m < this.MICRO_COUNT; m++) {
      const pts = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
      const curve = new THREE.CatmullRomCurve3(pts);
      const segU = 14;
      const segV = 6;
      const geo = this._initTubeGeometry(segU, segV);
      const mesh = new THREE.Mesh(geo, this.chitMat);
      mesh.frustumCulled = false;
      mesh.renderOrder = 3;
      this.simGroup.add(mesh);

      const ang = m * 1.15;
      const entryDir = new THREE.Vector3(Math.cos(ang), Math.sin(ang) * 0.7, (this._rand(m * 5 + 1) - 0.5) * 0.55).normalize();
      this.chitChains.push({
        mesh,
        curve,
        pts,
        segU,
        segV,
        entryDir,
        hasFrame: false,
        prevT: new THREE.Vector3(),
        startN: new THREE.Vector3(),
        cancelP: this.clays[m * 3].chitCancelP,
        phase: this._rand(m * 13 + 2) * Math.PI * 2,
      });

      const pMat = new THREE.SpriteMaterial({
        map: this.texPlus,
        transparent: true,
        opacity: 0.0,
        depthWrite: false,
        depthTest: false,
      });
      const pSpr = new THREE.Sprite(pMat);
      pSpr.scale.setScalar(0.11);
      pSpr.renderOrder = 6;
      this.simGroup.add(pSpr);
      this.chitPlusSprites.push({ sprite: pSpr, mat: pMat });
    }
  }

  // ── 6. Stage 02: 48 Glossy Golden-Amber PAC Ion Clusters + '+++' Glyphs ─────
  _buildPACIons() {
    this.PAC_COUNT = 48;
    const geo = new THREE.SphereGeometry(0.022, 12, 12);
    this.pacMat = new THREE.MeshPhysicalMaterial({
      color: 0xff6e0a,
      emissive: 0xe65100,
      emissiveIntensity: 0.55,
      roughness: 0.14,
      metalness: 0.04,
      clearcoat: 0.80,
      clearcoatRoughness: 0.10,
      transparent: true,
      opacity: 0.0,
    });
    this.pacMesh = new THREE.InstancedMesh(geo, this.pacMat, this.PAC_COUNT);
    this.pacMesh.renderOrder = 5;
    this.simGroup.add(this.pacMesh);

    this.pacData = [];
    this.pacTripleSprites = [];
    for (let i = 0; i < this.PAC_COUNT; i++) {
      const targetClay = i % this.CLAY_COUNT;
      const ang = i * 0.88;
      const entryOff = new THREE.Vector3(
        1.15 * Math.cos(ang),
        0.95 * Math.sin(ang),
        (this._rand(i * 9 + 2) - 0.5) * 0.72
      );
      this.pacData.push({
        targetClay,
        entryOff,
        cancelP: this.clays[targetClay].pacCancelP,
        phase: this._rand(i * 11 + 4) * Math.PI * 2,
      });

      if (i % 3 === 0) {
        const sMat = new THREE.SpriteMaterial({
          map: this.texTriplePlus,
          transparent: true,
          opacity: 0.0,
          depthWrite: false,
          depthTest: false,
        });
        const spr = new THREE.Sprite(sMat);
        spr.scale.set(0.18, 0.09, 1);
        spr.renderOrder = 7;
        this.simGroup.add(spr);
        this.pacTripleSprites.push({ idx: i, sprite: spr, mat: sMat });
      }
    }
  }

  // ── 7. Stage 03: 8 Long Non-Spiral Silky Pearl-White Anionic PAM Bridges ────
  // Stretches directly between neighboring pairs of the 4 dense micro-clumps & reels them together!
  _buildAnionicPAMBridges() {
    this.pamMat = new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      emissive: 0xc2e2f5,
      emissiveIntensity: 0.58,
      roughness: 0.12,
      metalness: 0.02,
      clearcoat: 0.92,
      clearcoatRoughness: 0.08,
      transparent: true,
      opacity: 0.0,
    });
    this.pamBeadGeo = new THREE.SphereGeometry(0.0135, 10, 10);
    this.pamBeadMat = new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      emissive: 0xbde0f5,
      emissiveIntensity: 0.58,
      roughness: 0.08,
      clearcoat: 0.92,
      clearcoatRoughness: 0.06,
      transparent: true,
      opacity: 0.0,
    });

    // Bridge pairs connecting ALL 4 neighboring dense clumps (zero spirals!)
    const specs = [
      [0, 1, 0.13, 0.4,  0.04, -0.02],
      [2, 3, -0.12, 1.2, -0.03, 0.04],
      [0, 2, 0.11, 2.0, -0.04,  0.03],
      [1, 3, -0.11, 2.8, 0.04, -0.03],
      [0, 3, 0.14, 3.6,  0.05,  0.02],
      [1, 2, -0.14, 4.4, -0.05, -0.02],
      [0, 1, -0.09, 5.1, -0.05,  0.05],
      [2, 3, 0.09, 5.8,  0.05, -0.04],
    ];
    this.pamBeadMesh = new THREE.InstancedMesh(this.pamBeadGeo, this.pamBeadMat, specs.length * 4);
    this.pamBeadMesh.renderOrder = 4;
    this.simGroup.add(this.pamBeadMesh);

    this.pamChains = specs.map(([ca, cb, amp, phase, ozA, ozB], idx) => {
      const pts = Array.from({ length: 6 }, () => new THREE.Vector3());
      const curve = new THREE.CatmullRomCurve3(pts);
      const segU = 22;
      const segV = 6;
      const geo = this._initTubeGeometry(segU, segV);
      const mesh = new THREE.Mesh(geo, this.pamMat);
      mesh.frustumCulled = false;
      mesh.renderOrder = 4;
      this.simGroup.add(mesh);
      return {
        mesh,
        curve,
        pts,
        segU,
        segV,
        ca,
        cb,
        amp,
        phase,
        ozA,
        ozB,
        growStartP: 0.45 + idx * 0.012,
        hasFrame: false,
        prevT: new THREE.Vector3(),
        startN: new THREE.Vector3(),
      };
    });
  }

  // ── 8. Stage 04: 20% Active Mineral Solidification Powder Platelets ─────────
  _buildSolidificationPowder() {
    this.SOLID_COUNT = 60;
    const geo = new THREE.CylinderGeometry(0.028, 0.026, 0.008, 6);
    const mat = new THREE.MeshStandardMaterial({
      color: 0xdccdb3, // Matte calcined kaolin / MgO / CaCl₂ mineral powder
      roughness: 0.64,
      metalness: 0.0,
      transparent: true,
      opacity: 0.0,
    });
    this.solidMesh = new THREE.InstancedMesh(geo, mat, this.SOLID_COUNT);
    this.solidMat = mat;
    this.solidMesh.renderOrder = 3;
    this.solidData = [];
    for (let i = 0; i < this.SOLID_COUNT; i++) {
      const ang = this._rand(i * 9 + 1) * Math.PI * 2;
      const rStart = 0.56 + this._rand(i * 9 + 2) * 0.48;
      const yStart = (this._rand(i * 9 + 3) - 0.15) * 1.15;
      const rEnd = 0.10 + Math.cbrt(this._rand(i * 9 + 4)) * 0.25;
      const theta = this._rand(i * 9 + 5) * Math.PI * 2;
      const phi = Math.acos(this._rand(i * 9 + 6) * 2 - 1);
      this.solidData.push({
        startPos: new THREE.Vector3(Math.cos(ang) * rStart, yStart, Math.sin(ang) * rStart),
        endOff: new THREE.Vector3(
          rEnd * Math.sin(phi) * Math.cos(theta),
          rEnd * Math.cos(phi) * 0.78,
          rEnd * Math.sin(phi) * Math.sin(theta)
        ),
        rot: new THREE.Euler(
          this._rand(i * 4 + 1) * Math.PI * 2,
          this._rand(i * 4 + 2) * Math.PI * 2,
          this._rand(i * 4 + 3) * Math.PI * 2
        ),
        scale: 0.65 + this._rand(i * 5) * 0.55,
        delay: this._rand(i * 17) * 0.12,
        phase: this._rand(i * 19) * Math.PI * 2,
      });
    }
    this.simGroup.add(this.solidMesh);
  }

  // ── 9. Expelled Syneresis Pore-Water Droplets ───────────────────────────────
  _buildExpelledWater() {
    this.DROP_COUNT = 36;
    const geo = new THREE.SphereGeometry(0.014, 10, 10);
    const mat = new THREE.MeshPhysicalMaterial({
      color: 0xcbeeff,
      emissive: 0x38bdf8,
      emissiveIntensity: 0.48,
      roughness: 0.08,
      clearcoat: 0.85,
      clearcoatRoughness: 0.06,
      transparent: true,
      opacity: 0.82,
    });
    this.dropMesh = new THREE.InstancedMesh(geo, mat, this.DROP_COUNT);
    this.dropData = [];
    for (let i = 0; i < this.DROP_COUNT; i++) {
      const ang = this._rand(i * 7 + 1) * Math.PI * 2;
      const r = 0.10 + this._rand(i * 7 + 2) * 0.22;
      this.dropData.push({
        start: new THREE.Vector3(Math.cos(ang) * r, (this._rand(i * 7 + 3) - 0.5) * 0.16, Math.sin(ang) * r),
        speed: 0.42 + this._rand(i * 7 + 4) * 0.36,
        delay: this._rand(i * 13 + 1) * 0.14,
      });
    }
    this.simGroup.add(this.dropMesh);
  }

  // ── 10. Subtle Bottom-Current Streamlines (Stage 04 deposit stability check) ─
  _buildCurrentStreamlines() {
    this.STREAM_COUNT = 20;
    const geo = new THREE.CylinderGeometry(0.0020, 0.0020, 0.40, 6);
    geo.rotateZ(Math.PI / 2);
    this.streamMat = new THREE.MeshBasicMaterial({
      color: 0x7dd3fc,
      transparent: true,
      opacity: 0.0,
      depthWrite: false,
    });
    this.streamMesh = new THREE.InstancedMesh(geo, this.streamMat, this.STREAM_COUNT);
    this.streamData = [];
    for (let i = 0; i < this.STREAM_COUNT; i++) {
      this.streamData.push({
        y: (this._rand(i * 4 + 1) - 0.5) * 0.75,
        z: (this._rand(i * 4 + 2) - 0.5) * 0.75,
        speed: 1.15 + this._rand(i * 4 + 3) * 0.70,
        offset: this._rand(i * 4 + 4) * 2.8,
        len: 0.65 + this._rand(i * 4 + 5) * 0.75,
      });
    }
    this.simGroup.add(this.streamMesh);
  }

  // ── 11. Abyssal Seabed Fallback (upgraded by Blender seabed.glb) ────────────
  _buildFallbackSeafloor() {
    this.seafloorGroup = new THREE.Group();
    this.seafloorGroup.position.set(0, -1.04, 0);
    const floorGeo = new THREE.PlaneGeometry(8.5, 8.5, 36, 36);
    floorGeo.rotateX(-Math.PI / 2);
    const pos = floorGeo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const z = pos.getZ(i);
      pos.setY(i, 0.024 * Math.sin(x * 3.1 + z * 1.1));
    }
    floorGeo.computeVertexNormals();
    this.fallbackFloorMat = new THREE.MeshStandardMaterial({
      color: 0x132236,
      roughness: 0.88,
      metalness: 0.02,
      transparent: true,
      opacity: 0.0,
    });
    this.fallbackFloorMesh = new THREE.Mesh(floorGeo, this.fallbackFloorMat);
    this.seafloorGroup.add(this.fallbackFloorMesh);
    this.simGroup.add(this.seafloorGroup);
  }

  // ── Load Blender Draco GLBs (hex_clay.glb, seabed.glb, labels.glb) ──────────
  _loadBlenderAssets() {
    const dracoPath = window.qualifyAssetUrl ? window.qualifyAssetUrl("/draco/") : "./draco/";
    const dracoLoader = new DRACOLoader();
    dracoLoader.setDecoderPath(dracoPath);
    this._dracoLoader = dracoLoader;

    const gltfLoader = new GLTFLoader();
    gltfLoader.setDRACOLoader(dracoLoader);

    let pending = 3;
    const done = () => {
      pending -= 1;
      if (pending <= 0 && this._dracoLoader === dracoLoader) {
        dracoLoader.dispose();
        this._dracoLoader = null;
      }
    };

    const q = (p) => (window.qualifyAssetUrl ? window.qualifyAssetUrl(p) : "." + p);

    // 1. Beveled Hexagonal Kaolin Crystal Geometry (from Blender icons.py)
    gltfLoader.load(
      q("/models/hex_clay.glb?v=20261221d"),
      (gltf) => {
        if (this.disposed) { this._disposeObject3D(gltf.scene); done(); return; }
        let hexGeo = null;
        gltf.scene.traverse((child) => {
          if (child.isMesh && child.name.includes("HexClay_Stacked")) hexGeo = child.geometry;
        });
        if (!hexGeo) {
          gltf.scene.traverse((child) => { if (child.isMesh && !hexGeo) hexGeo = child.geometry; });
        }
        if (hexGeo && this.clayMesh) {
          this.clayMesh.geometry.dispose();
          this.clayMesh.geometry = hexGeo;
        }
        this._disposeObject3D(gltf.scene, new Set(hexGeo ? [hexGeo] : []));
        done();
      },
      undefined,
      () => done()
    );

    // 2. Sculpted Abyssal Seabed
    gltfLoader.load(
      q("/models/seabed.glb?v=20261118"),
      (gltf) => {
        if (this.disposed) { this._disposeObject3D(gltf.scene); done(); return; }
        this.blenderSeabed = gltf.scene;
        this.seabedMaterials = [];
        this.blenderSeabed.traverse((child) => {
          if (child.isMesh && child.material) {
            child.material.transparent = true;
            child.material.opacity = 0.0;
            child.material.needsUpdate = true;
            this.seabedMaterials.push(child.material);
          }
        });
        if (this.fallbackFloorMesh) {
          this.seafloorGroup.remove(this.fallbackFloorMesh);
          this.fallbackFloorMesh.geometry.dispose();
          this.fallbackFloorMat.dispose();
          this.fallbackFloorMesh = null;
          this.fallbackFloorMat = null;
        }
        this.seafloorGroup.add(this.blenderSeabed);
        done();
      },
      undefined,
      () => done()
    );

    // 3. Crisp Extruded 3D Labels (labels.glb)
    gltfLoader.load(
      q("/models/labels.glb?v=20261221b"),
      (gltf) => {
        if (this.disposed) { this._disposeObject3D(gltf.scene); done(); return; }
        const specs = [
          {
            meshName: "Label_Chitosan",
            pStart: 0.02, pPeakIn: 0.06, pPeakOut: 0.21, pEnd: 0.25,
            offsetUp: 0.22, lineColor: 0x14d4ff,
            anchorFn: () => this.microCurCenters[4].clone().applyMatrix4(this.simGroup.matrixWorld),
          },
          {
            meshName: "Label_Sediment",
            pStart: 0.03, pPeakIn: 0.07, pPeakOut: 0.21, pEnd: 0.25,
            offsetUp: -0.22, lineColor: 0xff5a45,
            anchorFn: () => this.clays[12].curPos.clone().applyMatrix4(this.simGroup.matrixWorld),
          },
          {
            meshName: "Label_PAC",
            pStart: 0.26, pPeakIn: 0.30, pPeakOut: 0.46, pEnd: 0.50,
            offsetUp: 0.24, lineColor: 0xff8c1a,
            anchorFn: () => this.clumpCenters[1].clone().applyMatrix4(this.simGroup.matrixWorld),
          },
          {
            meshName: "Label_PAM",
            pStart: 0.50, pPeakIn: 0.54, pPeakOut: 0.70, pEnd: 0.74,
            offsetUp: 0.24, lineColor: 0xe8f1f6,
            anchorFn: () => this._vC.addVectors(this.clumpCenters[1], this.clumpCenters[3]).multiplyScalar(0.5).clone().applyMatrix4(this.simGroup.matrixWorld),
          },
          {
            meshName: "Label_PoreWater",
            pStart: 0.58, pPeakIn: 0.62, pPeakOut: 0.73, pEnd: 0.77,
            offsetUp: -0.20, lineColor: 0x99e0ff,
            anchorFn: () => this.clumpCenters[3].clone().applyMatrix4(this.simGroup.matrixWorld),
          },
          {
            meshName: "Label_Solidifier",
            pStart: 0.75, pPeakIn: 0.79, pPeakOut: 0.90, pEnd: 0.94,
            offsetUp: 0.22, lineColor: 0xdccdb3,
            anchorFn: () => {
              const s4 = this._smoothstep(0.75, 0.96, this.smoothProgress);
              return new THREE.Vector3(0.20, this._lerp(0.14, -0.68, s4), 0.12).applyMatrix4(this.simGroup.matrixWorld);
            },
          },
          {
            meshName: "Label_Deposit",
            pStart: 0.84, pPeakIn: 0.88, pPeakOut: 0.97, pEnd: 1.01,
            offsetUp: -0.10, lineColor: 0xe2e8f0,
            anchorFn: () => new THREE.Vector3(0.18, -0.78, 0.10).applyMatrix4(this.simGroup.matrixWorld),
          },
        ];

        for (const sp of specs) {
          let found = null;
          gltf.scene.traverse((child) => {
            if (child.isMesh && child.name.includes(sp.meshName)) found = child;
          });
          if (!found) continue;

          const origMat = found.material;
          const mat = origMat.clone();
          if (origMat && typeof origMat.dispose === "function") origMat.dispose();
          mat.transparent = true;
          mat.opacity = 0.0;
          mat.depthWrite = false;
          mat.depthTest = false;
          mat.fog = false;
          found.material = mat;
          found.renderOrder = 50;
          found.visible = false;

          found.geometry.computeBoundingBox();
          const bb = found.geometry.boundingBox;
          const h = Math.max(0.01, bb.max.y - bb.min.y);
          const w = Math.max(0.01, bb.max.x - bb.min.x);
          const sc = 0.044 / h;
          found.scale.setScalar(sc);

          const padX = 0.018 / sc;
          const padY = 0.012 / sc;
          const bgW = w + padX * 2;
          const bgH = h + padY * 2;
          const rx = -padX;
          const ry = bb.min.y - padY;
          const rad = Math.min(bgH * 0.22, 0.014 / sc);
          const shape = new THREE.Shape();
          shape.moveTo(rx + rad, ry);
          shape.lineTo(rx + bgW - rad, ry);
          shape.quadraticCurveTo(rx + bgW, ry, rx + bgW, ry + rad);
          shape.lineTo(rx + bgW, ry + bgH - rad);
          shape.quadraticCurveTo(rx + bgW, ry + bgH, rx + bgW - rad, ry + bgH);
          shape.lineTo(rx + rad, ry + bgH);
          shape.quadraticCurveTo(rx, ry + bgH, rx, ry + bgH - rad);
          shape.lineTo(rx, ry + rad);
          shape.quadraticCurveTo(rx, ry, rx + rad, ry);

          const bgMat = new THREE.MeshBasicMaterial({
            color: 0x030811, transparent: true, opacity: 0.0,
            depthWrite: false, depthTest: false, fog: false,
          });
          const bgMesh = new THREE.Mesh(new THREE.ShapeGeometry(shape), bgMat);
          bgMesh.position.z = -0.002 / sc;
          bgMesh.renderOrder = 49;
          found.add(bgMesh);

          const barMat = new THREE.MeshBasicMaterial({
            color: sp.lineColor, transparent: true, opacity: 0.0,
            depthWrite: false, depthTest: false, fog: false,
          });
          const barMesh = new THREE.Mesh(new THREE.PlaneGeometry(0.0055 / sc, bgH * 0.72), barMat);
          barMesh.position.set(rx + 0.008 / sc, (bb.min.y + bb.max.y) * 0.5, -0.001 / sc);
          barMesh.renderOrder = 50;
          found.add(barMesh);
          this.scene.add(found);

          const lineGeo = new THREE.BufferGeometry();
          lineGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(9), 3));
          const lineMat = new THREE.LineBasicMaterial({
            color: sp.lineColor, transparent: true, opacity: 0.0,
            depthWrite: false, depthTest: false, fog: false,
          });
          const line = new THREE.Line(lineGeo, lineMat);
          line.renderOrder = 49;
          line.visible = false;
          this.scene.add(line);

          const dotMat = new THREE.MeshBasicMaterial({
            color: sp.lineColor, transparent: true, opacity: 0.0,
            depthWrite: false, depthTest: false, fog: false,
          });
          const dot = new THREE.Mesh(new THREE.SphereGeometry(0.009, 8, 8), dotMat);
          dot.renderOrder = 50;
          dot.visible = false;
          this.scene.add(dot);

          this.calloutItems.push({ spec: sp, mesh: found, mat, bgMat, barMat, line, lineMat, dot, dotMat });
        }
        this._disposeObject3D(gltf.scene);
        done();
      },
      undefined,
      () => done()
    );
  }

  // ── Public Controls ─────────────────────────────────────────────────────────
  setProgress(progress, uArr) {
    this.progress = progress;
    if (uArr && uArr.length >= 4) this.uArr = uArr;
  }

  setSize(w, h) {
    if (this.disposed || !w || !h) return;
    this.width = w;
    this.height = h;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.maxPixelRatio));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  setPaused(paused) {
    if (this.disposed) return;
    const next = !!paused;
    if (this.paused === next) return;
    this.paused = next;
    if (this.paused) {
      if (this.rafId) { cancelAnimationFrame(this.rafId); this.rafId = null; }
    } else if (!this.rafId) {
      this.rafId = requestAnimationFrame(this._animate);
    }
  }

  // ── Main Continuous RAF Loop (zero allocations) ─────────────────────────────
  _animate() {
    if (this.disposed || this.paused) { this.rafId = null; return; }
    const elapsed = this.clock.getElapsedTime();

    this.smoothProgress += (this.progress - this.smoothProgress) * 0.085;
    const p = Math.abs(this.progress - this.smoothProgress) < 0.0004 ? this.progress : this.smoothProgress;

    // 4-Stage Scientific Transitions
    const s1 = this._smoothstep(0.06, 0.24, p);  // Chitosan loose micro-flocs
    const s2 = this._smoothstep(0.26, 0.47, p);  // PAC aggressive clumping into 4 dense micro-clumps
    const s3 = this._smoothstep(0.55, 0.74, p);  // Anionic PAM reeling all 4 clumps into 1 macro-floc
    const s4 = this._smoothstep(0.75, 0.96, p);  // Mineral solidification + rapid seabed plunge

    // Progressive gravity settling (matches solver.py!)
    const masterDropY =
      -0.04 * s1 -
      0.09 * s2 -
      0.14 * s3 -
      0.56 * Math.pow(s4, 1.45);

    // Subtle museum camera choreography
    this.camera.position.set(
      this._lerp(0.14, 0.26, s2) - s4 * 0.06,
      this._lerp(0.14, 0.28, s4),
      this._lerp(3.05, 2.95, s2) + s3 * 0.14 + s4 * 0.34
    );
    this.lookTarget.set(-0.22, this._lerp(0.02, -0.44, s4), 0.0);
    this.camera.lookAt(this.lookTarget);

    // Very gentle turntable rotation (slow enough to clearly follow bridges & clumps)
    this.simGroup.rotation.y = Math.sin(elapsed * 0.18) * 0.14 + (p - 0.5) * 0.28;

    // 1. Update live clump centers
    for (let c = 0; c < this.CLUMP_COUNT; c++) {
      this.clumpCenters[c].lerpVectors(this.clumpOpen[c], this.clumpMerged[c], s3);
      this.clumpCenters[c].y += masterDropY;
    }

    // 2. Update 36 Hexagonal Kaolin Platelets + Charge Halos + '−' Glyphs
    for (let m = 0; m < this.MICRO_COUNT; m++) this.microCurCenters[m].set(0, 0, 0);

    for (let i = 0; i < this.CLAY_COUNT; i++) {
      const d = this.clays[i];
      // Repulsive electrostatic bounce during Stage 00/01 (calms down as charge cancels)
      const wobbleAmp = (1.0 - s1 * 0.65) * (1.0 - s2) * 0.032;
      const wx = Math.sin(elapsed * 1.15 + d.phase) * wobbleAmp;
      const wy = Math.cos(elapsed * 0.95 + d.phase * 1.3) * wobbleAmp;
      const wz = Math.sin(elapsed * 0.85 + d.phase * 0.7) * wobbleAmp;

      // Stage 0 -> Stage 01 (loose micro-floc)
      this._vA.lerpVectors(d.initPos, d.microPos, s1);
      this._vA.y += masterDropY * (1.0 - s2);

      // Stage 02/03/04 (dense clump -> merged macro-floc)
      this._vB.copy(this.clumpCenters[d.clump]).addScaledVector(d.clumpOffset, 1.0 - s4 * 0.10);

      d.curPos.lerpVectors(this._vA, this._vB, s2);
      d.curPos.x += wx;
      d.curPos.y += wy;
      d.curPos.z += wz;
      this.microCurCenters[d.micro].add(d.curPos);

      this.dummy.position.copy(d.curPos);
      this.dummy.rotation.set(
        d.rot0.x + elapsed * 0.08 * (1 - s2 * 0.7),
        d.rot0.y + elapsed * 0.11 * (1 - s2 * 0.7),
        d.rot0.z + Math.sin(elapsed * 0.35 + d.phase) * 0.06
      );
      this.dummy.scale.setScalar(d.scale);
      this.dummy.updateMatrix();
      this.clayMesh.setMatrixAt(i, this.dummy.matrix);

      // Charge state: −2 (coral) -> −1 after Chitosan (muted teal) -> 0 after PAC (invisible!)
      const cChit = this._smoothstep(d.chitCancelP - 0.02, d.chitCancelP + 0.05, p);
      const cPac = this._smoothstep(d.pacCancelP - 0.02, d.pacCancelP + 0.05, p);

      const haloObj = this.halos[i];
      const haloAlpha = (0.72 * (1 - cChit) + 0.42 * cChit) * (1 - cPac);
      haloObj.sprite.visible = haloAlpha > 0.02;
      if (haloObj.sprite.visible) {
        haloObj.sprite.position.copy(d.curPos);
        haloObj.sprite.scale.setScalar(d.scale * (0.28 + 0.03 * Math.sin(elapsed * 2.5 + d.phase)));
        haloObj.mat.color.lerpColors(this._cCoral, this._cTeal, cChit);
        haloObj.mat.opacity = haloAlpha;
      }

      const minusObj = this.minusSprites[i];
      const mAlpha = (1 - cPac) * (0.95 - cChit * 0.25);
      minusObj.sprite.visible = mAlpha > 0.03 && i % 2 === 0;
      if (minusObj.sprite.visible) {
        minusObj.sprite.position.set(d.curPos.x - 0.045, d.curPos.y + 0.055, d.curPos.z + 0.085);
        minusObj.mat.opacity = mAlpha;
      }
    }
    for (let m = 0; m < this.MICRO_COUNT; m++) this.microCurCenters[m].multiplyScalar(1 / 3);
    this.clayMesh.instanceMatrix.needsUpdate = true;

    // 3. Update Expanding Neutralisation / Repulsion Flash Rings
    for (let i = 0; i < this.rings.length; i++) {
      const r = this.rings[i];
      const t = (p - r.startP) / r.durP;
      if (t <= 0 || t >= 1) { r.mesh.visible = false; continue; }
      r.mesh.visible = true;
      r.mesh.position.copy(this.clays[r.targetId].curPos);
      r.mesh.quaternion.copy(this.camera.quaternion);
      r.mesh.scale.setScalar(0.35 + t * 1.95);
      r.mat.opacity = Math.sin(t * Math.PI) * 0.88;
    }

    // 4. Update Stage 01: 12 Short Cyan Chitosan Beaded Chains + '+' Glyphs
    const chitAlpha = this._smoothstep(0.01, 0.07, p) * (1.0 - s4 * 0.45);
    this.chitMat.opacity = chitAlpha * 0.94;
    this.chitBeadMat.opacity = chitAlpha;
    this.chitBeadMesh.visible = chitAlpha > 0.02;

    for (let m = 0; m < this.MICRO_COUNT; m++) {
      const ch = this.chitChains[m];
      ch.mesh.visible = chitAlpha > 0.02;
      if (!ch.mesh.visible) { this.chitPlusSprites[m].sprite.visible = false; continue; }

      const dockT = this._smoothstep(0.03 + (m % 4) * 0.015, ch.cancelP + 0.04, p);
      this._vA.copy(this.microCurCenters[m]).addScaledVector(ch.entryDir, (1 - dockT) * 0.65);

      const span = this._lerp(0.18, 0.125, s2);
      for (let k = 0; k < 4; k++) {
        const u = k / 3 - 0.5;
        ch.pts[k].set(
          this._vA.x + u * span * 1.6 * Math.cos(m * 0.9),
          this._vA.y + u * span * 0.85 * Math.sin(m * 1.1) + Math.sin(elapsed * 1.6 + k * 1.4 + ch.phase) * 0.022 * (1 - dockT * 0.6),
          this._vA.z + u * span * 0.7 * Math.sin(m * 0.5)
        );
      }
      this._updateTubeInPlace(ch, 0.0095 * this._lerp(1.0, 0.72, s2), 1.0);

      for (let b = 0; b < 4; b++) {
        ch.curve.getPoint((b + 0.5) / 4, this._vB);
        this.dummy.position.copy(this._vB);
        this.dummy.rotation.set(0, 0, 0);
        this.dummy.scale.setScalar(this._lerp(1.0, 0.78, s2));
        this.dummy.updateMatrix();
        this.chitBeadMesh.setMatrixAt(m * 4 + b, this.dummy.matrix);
      }

      const plusObj = this.chitPlusSprites[m];
      const plusAlpha = chitAlpha * (1.0 - this._smoothstep(ch.cancelP, ch.cancelP + 0.06, p));
      plusObj.sprite.visible = plusAlpha > 0.03;
      if (plusObj.sprite.visible) {
        plusObj.sprite.position.set(this._vA.x + 0.04, this._vA.y + 0.075, this._vA.z + 0.09);
        plusObj.mat.opacity = plusAlpha;
      }
    }
    this.chitBeadMesh.instanceMatrix.needsUpdate = true;

    // 5. Update Stage 02: 48 Glossy Amber PAC Ion Clusters + '+++' Glyphs
    const pacAlpha = this._smoothstep(0.22, 0.28, p) * (1.0 - s4 * 0.45);
    this.pacMat.opacity = pacAlpha;
    this.pacMesh.visible = pacAlpha > 0.02;
    if (this.pacMesh.visible) {
      for (let i = 0; i < this.PAC_COUNT; i++) {
        const pd = this.pacData[i];
        const moveT = this._smoothstep(0.22, pd.cancelP + 0.04, p);
        this._vA.copy(this.clays[pd.targetClay].curPos);
        this._vB.copy(this._vA).addScaledVector(pd.entryOff, 1 - moveT);
        const sc = Math.min(1, moveT * 2.5) * this._lerp(1.12, 0.62, this._smoothstep(pd.cancelP, pd.cancelP + 0.12, p));
        this.dummy.position.copy(this._vB);
        this.dummy.rotation.set(0, 0, 0);
        this.dummy.scale.setScalar(sc);
        this.dummy.updateMatrix();
        this.pacMesh.setMatrixAt(i, this.dummy.matrix);
      }
      this.pacMesh.instanceMatrix.needsUpdate = true;
    }
    for (let j = 0; j < this.pacTripleSprites.length; j++) {
      const tp = this.pacTripleSprites[j];
      const pd = this.pacData[tp.idx];
      const moveT = this._smoothstep(0.22, pd.cancelP + 0.04, p);
      const a = pacAlpha * Math.min(1, moveT * 2.4) * (1.0 - this._smoothstep(pd.cancelP, pd.cancelP + 0.06, p));
      tp.sprite.visible = a > 0.03;
      if (tp.sprite.visible) {
        this._vA.copy(this.clays[pd.targetClay].curPos).addScaledVector(pd.entryOff, 1 - moveT);
        tp.sprite.position.set(this._vA.x, this._vA.y + 0.065, this._vA.z + 0.09);
        tp.mat.opacity = a;
      }
    }

    // 6. Update Stage 03: 8 Long Wavy Non-Spiral Pearl-White Anionic PAM Bridges
    const pamAlpha = this._smoothstep(0.44, 0.51, p) * (1.0 - s4 * 0.18);
    this.pamMat.opacity = pamAlpha * 0.96;
    this.pamBeadMat.opacity = pamAlpha;
    this.pamBeadMesh.visible = pamAlpha > 0.02;

    for (let i = 0; i < this.pamChains.length; i++) {
      const ch = this.pamChains[i];
      const growT = this._smoothstep(ch.growStartP, ch.growStartP + 0.09, p);
      ch.mesh.visible = pamAlpha > 0.02 && growT > 0.02;
      if (!ch.mesh.visible) continue;

      this._vA.copy(this.clumpCenters[ch.ca]);
      this._vB.copy(this.clumpCenters[ch.cb]);
      this._vA.z += ch.ozA;
      this._vB.z += ch.ozB;

      // Graceful long wavy S-curve drape between neighboring clumps (NO spirals!)
      const taut = 1.0 - 0.38 * s3;
      for (let k = 0; k < 6; k++) {
        const t = k / 5;
        const env = Math.sin(t * Math.PI);
        ch.pts[k].lerpVectors(this._vA, this._vB, t);
        ch.pts[k].y += env * ch.amp * Math.cos(t * Math.PI * 1.6 + ch.phase) * taut;
        ch.pts[k].z += env * 0.09 * Math.sin(t * Math.PI * 2.0 + ch.phase + elapsed * 0.8) * taut;
      }
      this._updateTubeInPlace(ch, 0.0112, growT);

      for (let b = 0; b < 4; b++) {
        const u = ((b + 0.5) / 4) * growT;
        ch.curve.getPoint(u, this._vD);
        this.dummy.position.copy(this._vD);
        this.dummy.rotation.set(0, 0, 0);
        this.dummy.scale.setScalar(Math.min(1, growT * 2.5));
        this.dummy.updateMatrix();
        this.pamBeadMesh.setMatrixAt(i * 4 + b, this.dummy.matrix);
      }
    }
    this.pamBeadMesh.instanceMatrix.needsUpdate = true;

    // 7. Update Expelled Pore-Water Droplets (rising upward as PAM compacts macro-floc)
    for (let i = 0; i < this.DROP_COUNT; i++) {
      const wd = this.dropData[i];
      const wt = this._smoothstep(0.56 + wd.delay, 0.80 + wd.delay, p);
      if (wt <= 0.01 || wt >= 0.99) {
        this.dummy.scale.setScalar(0);
      } else {
        this.dummy.position.set(
          wd.start.x * (1 + wt * 0.95),
          wd.start.y + masterDropY * 0.65 + wt * wd.speed * 0.95,
          wd.start.z * (1 + wt * 0.85)
        );
        const s = Math.sin(wt * Math.PI) * 1.15;
        this.dummy.scale.set(s, s * 1.32, s);
      }
      this.dummy.updateMatrix();
      this.dropMesh.setMatrixAt(i, this.dummy.matrix);
    }
    this.dropMesh.instanceMatrix.needsUpdate = true;

    // 8. Update Stage 04: 20% Active Mineral Solidification Powder Platelets
    const solVis = this._smoothstep(0.72, 0.80, p);
    this.solidMat.opacity = solVis;
    this.solidMesh.visible = solVis > 0.01;
    if (this.solidMesh.visible) {
      for (let i = 0; i < this.SOLID_COUNT; i++) {
        const sd = this.solidData[i];
        const packT = this._smoothstep(0.72 + sd.delay, 0.88 + sd.delay, p);
        this._vA.copy(sd.startPos);
        this._vB.copy(sd.endOff);
        this._vB.y += masterDropY;
        this._vC.lerpVectors(this._vA, this._vB, packT);
        this.dummy.position.copy(this._vC);
        this.dummy.rotation.set(
          sd.rot.x + elapsed * 0.1 * (1 - packT),
          sd.rot.y + elapsed * 0.12 * (1 - packT),
          sd.rot.z
        );
        this.dummy.scale.setScalar(sd.scale * Math.min(1, solVis * 1.5));
        this.dummy.updateMatrix();
        this.solidMesh.setMatrixAt(i, this.dummy.matrix);
      }
      this.solidMesh.instanceMatrix.needsUpdate = true;
    }

    // 9. Gentle bottom-current streamlines in Stage 04 showing deposit stability
    const flowVis = this._smoothstep(0.82, 0.92, p) * 0.36;
    this.streamMat.opacity = flowVis;
    this.streamMesh.visible = flowVis > 0.01;
    if (this.streamMesh.visible) {
      for (let i = 0; i < this.STREAM_COUNT; i++) {
        const st = this.streamData[i];
        const rawX = ((elapsed * st.speed + st.offset) % 2.8) - 1.4;
        this.dummy.position.set(rawX, st.y * 0.45 + masterDropY + 0.1, st.z);
        this.dummy.rotation.set(0, 0, 0);
        this.dummy.scale.set(st.len, 1, 1);
        this.dummy.updateMatrix();
        this.streamMesh.setMatrixAt(i, this.dummy.matrix);
      }
      this.streamMesh.instanceMatrix.needsUpdate = true;
    }

    // 10. Sculpted Abyssal Seabed fade-in
    const seabedVis = this._smoothstep(0.68, 0.86, p);
    if (this.seabedMaterials) {
      for (let m = 0; m < this.seabedMaterials.length; m++) this.seabedMaterials[m].opacity = seabedVis;
    }
    if (this.fallbackFloorMat) this.fallbackFloorMat.opacity = seabedVis * 0.95;

    // 11. Ambient marine snow drift
    if (this.snowPoints) {
      const sPos = this.snowPoints.geometry.attributes.position;
      for (let i = 0; i < this.SNOW_COUNT; i++) {
        const sd = this.snowData[i];
        const ny = ((sd.y - elapsed * sd.speed + 1.9) % 3.8) - 1.9;
        const nx = sd.x + Math.sin(elapsed * 0.35 + sd.phase) * 0.04;
        sPos.setXYZ(i, nx, ny, sd.z);
      }
      sPos.needsUpdate = true;
    }

    // 12. 3D Extruded Callout Labels (guaranteed unclipped right margin!)
    if (this.calloutItems && this.calloutItems.length > 0) {
      this.simGroup.updateMatrixWorld(true);
      this.camera.updateMatrixWorld(true);
      for (let c = 0; c < this.calloutItems.length; c++) {
        const item = this.calloutItems[c];
        const sp = item.spec;
        const fadeIn = this._smoothstep(sp.pStart, sp.pPeakIn, p);
        const fadeOut = 1.0 - this._smoothstep(sp.pPeakOut, sp.pEnd, p);
        const alpha = fadeIn * fadeOut;

        if (alpha <= 0.01) {
          item.mesh.visible = false;
          item.line.visible = false;
          item.dot.visible = false;
          continue;
        }
        item.mesh.visible = true;
        item.line.visible = true;
        item.dot.visible = true;
        item.mat.opacity = alpha * 0.98;
        item.bgMat.opacity = alpha * 0.85;
        item.barMat.opacity = alpha * 0.95;
        item.lineMat.opacity = alpha * 0.85;
        item.dotMat.opacity = alpha * 0.95;

        const anc = sp.anchorFn();
        const safeX = Math.max(0.32, Math.min(0.72, anc.x));
        this._vAnchor.set(safeX, anc.y, anc.z);
        const labelX = Math.max(0.84, Math.min(0.98, safeX + 0.18));
        const elbowX = labelX - 0.05;
        const elbowY = anc.y + sp.offsetUp * 0.72;
        const elbowZ = Math.max(0.22, anc.z + 0.18);

        item.dot.position.copy(this._vAnchor);
        item.mesh.position.set(labelX, elbowY, elbowZ);
        item.mesh.quaternion.copy(this.camera.quaternion);

        const lAttr = item.line.geometry.attributes.position;
        lAttr.setXYZ(0, this._vAnchor.x, this._vAnchor.y, this._vAnchor.z);
        lAttr.setXYZ(1, elbowX, elbowY, elbowZ);
        lAttr.setXYZ(2, labelX - 0.014, elbowY, elbowZ);
        lAttr.needsUpdate = true;
      }
    }

    this.renderer.render(this.scene, this.camera);
    this.rafId = requestAnimationFrame(this._animate);
  }

  // ── Full Cleanup & Disposal ─────────────────────────────────────────────────
  _disposeMaterial(mat, dM, dT) {
    if (!mat || dM.has(mat)) return;
    dM.add(mat);
    for (const k in mat) {
      const v = mat[k];
      if (v && v.isTexture && !dT.has(v)) { dT.add(v); v.dispose(); }
    }
    if (typeof mat.dispose === "function") mat.dispose();
  }

  _disposeObject3D(root, skipGeos = null, dG = new Set(), dM = new Set(), dT = new Set()) {
    if (!root) return;
    root.traverse((obj) => {
      if (obj.geometry && (!skipGeos || !skipGeos.has(obj.geometry)) && !dG.has(obj.geometry)) {
        dG.add(obj.geometry);
        obj.geometry.dispose();
      }
      if (obj.material) {
        if (Array.isArray(obj.material)) obj.material.forEach((m) => this._disposeMaterial(m, dM, dT));
        else this._disposeMaterial(obj.material, dM, dT);
      }
      if (obj.isInstancedMesh && typeof obj.dispose === "function") obj.dispose();
    });
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    if (this.rafId) { cancelAnimationFrame(this.rafId); this.rafId = null; }
    if (this._dracoLoader) { this._dracoLoader.dispose(); this._dracoLoader = null; }

    const dG = new Set();
    const dM = new Set();
    const dT = new Set();
    if (this.calloutItems) {
      for (const item of this.calloutItems) {
        if (item.mesh) { this._disposeObject3D(item.mesh, null, dG, dM, dT); this.scene.remove(item.mesh); }
        if (item.line) { this._disposeObject3D(item.line, null, dG, dM, dT); this.scene.remove(item.line); }
        if (item.dot) { this._disposeObject3D(item.dot, null, dG, dM, dT); this.scene.remove(item.dot); }
      }
      this.calloutItems.length = 0;
    }
    this._disposeObject3D(this.scene, null, dG, dM, dT);
    this.scene.clear();
    if (this._envRT) { this._envRT.dispose(); this._envRT = null; }
    if (this.texMinus) this.texMinus.dispose();
    if (this.texPlus) this.texPlus.dispose();
    if (this.texTriplePlus) this.texTriplePlus.dispose();
    if (this.texHalo) this.texHalo.dispose();
    if (this.renderer) {
      if (this.renderer.renderLists) this.renderer.renderLists.dispose();
      this.renderer.dispose();
    }
  }
}
