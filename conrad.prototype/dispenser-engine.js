/**
 * Conrad Prototype — Portable Settling-Solidification Dispenser 3D Viewer
 *
 * - Studio image-based lighting (procedural PMREM) + neutral key/fill/rim for a realistic graphite finish
 * - Soft gradient ground shadow (no hard-edged disc)
 * - Damped orbit with inertia, click-safe auto-rotate, pinch/wheel zoom
 * - getPose()/setPose()/renderFrame()/animateDist() so the card preview and the fullscreen viewer
 *   can share one continuous camera pose (seamless open/close transition)
 * - Zero per-frame allocations; full dispose
 */

import * as THREE from "./assets/js/lib/three.module.js";
import { GLTFLoader } from "./assets/js/lib/GLTFLoader.js";
import { DRACOLoader } from "./assets/js/lib/DRACOLoader.js";

const FRONT = Math.PI; // camera on -Z sees the device front (+Y in Blender)

export const PART_PRESETS = {
  housing:    { yaw: FRONT - 0.62, pitch: 0.26, dist: 1.0,  mesh: "Part_Housing",     anchor: "Anchor_Housing" },
  cartridges: { yaw: FRONT + 0.10, pitch: 0.14, dist: 0.78, mesh: "Part_Cartridge_",  anchor: "Anchor_Cartridges" },
  pump:       { yaw: FRONT - 0.20, pitch: 0.10, dist: 0.74, mesh: "Part_Pump",        anchor: "Anchor_Pump" },
  mix:        { yaw: FRONT + 0.30, pitch: -0.10, dist: 0.78, mesh: "Part_MixChamber", anchor: "Anchor_MixChamber" },
  nozzle:     { yaw: FRONT + 0.34, pitch: -0.20, dist: 0.80, mesh: "Part_Nozzle",     anchor: "Anchor_Nozzle" },
  sensor:     { yaw: FRONT - 1.10, pitch: 0.12, dist: 0.74, mesh: "Part_Sensor",      anchor: "Anchor_Sensor" },
  handle:     { yaw: FRONT - 0.40, pitch: 0.46, dist: 0.88, mesh: "Part_Handle",      anchor: "Anchor_Handle" },
};

export const CRAWLER_PART_PRESETS = {
  chassis:   { yaw: FRONT - 0.86, pitch: 0.24, dist: 1.48, mesh: "Part_Chassis",   anchor: "Anchor_Chassis" },
  tanks:     { yaw: FRONT - 1.28, pitch: 0.16, dist: 0.98, mesh: "Part_Tank_",     anchor: "Anchor_Tanks" },
  pumps:     { yaw: FRONT - 1.42, pitch: 0.06, dist: 0.96, mesh: "Part_Pumps",     anchor: "Anchor_Pumps" },
  intake:    { yaw: FRONT - 1.18, pitch: -0.08, dist: 1.02, mesh: "Part_Intake",   anchor: "Anchor_Intake" },
  diffuser:  { yaw: FRONT - 1.48, pitch: -0.14, dist: 1.02, mesh: "Part_Diffuser", anchor: "Anchor_Diffuser" },
  adcp:      { yaw: FRONT - 0.45, pitch: 0.14, dist: 0.98, mesh: "Part_ADCP",      anchor: "Anchor_ADCP" },
  umbilical: { yaw: FRONT - 0.90, pitch: 0.44, dist: 1.08, mesh: "Part_Umbilical", anchor: "Anchor_Umbilical" },
};

export const CARTRIDGES_PART_PRESETS = {
  chitosan: { yaw: FRONT + 0.26, pitch: 0.14, dist: 0.88, mesh: "Part_Cartridge_Chitosan", anchor: "Anchor_Chitosan" },
  pac:      { yaw: FRONT - 0.10, pitch: 0.14, dist: 0.88, mesh: "Part_Cartridge_PAC",      anchor: "Anchor_PAC" },
  pam:      { yaw: FRONT - 0.42, pitch: 0.14, dist: 0.88, mesh: "Part_Cartridge_PAM",      anchor: "Anchor_PAM" },
};

export const DEFAULT_VIEW = { yaw: FRONT - 0.58, pitch: 0.22, dist: 1.04 };
export const CRAWLER_DEFAULT_VIEW = { yaw: FRONT - 0.72, pitch: 0.24, dist: 1.48 };
export const CARTRIDGES_DEFAULT_VIEW = { yaw: FRONT - 0.34, pitch: 0.16, dist: 1.18 };
export const PREVIEW_DIST = 1.04;
export const CRAWLER_PREVIEW_DIST = 1.48;
export const CARTRIDGES_PREVIEW_DIST = 1.18;
const LOOK_Y = -0.045;
const GROUND_Y = -0.2905;

const easeInOutCubic = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

// Module-level shared Draco decoder (prevents competing WASM workers & ERR_ABORTED)
let _sharedDracoLoader = null;
function getSharedDracoLoader() {
  if (!_sharedDracoLoader) {
    _sharedDracoLoader = new DRACOLoader();
    _sharedDracoLoader.setDecoderPath(
      window.qualifyAssetUrl ? window.qualifyAssetUrl("/draco/") : "./draco/"
    );
  }
  return _sharedDracoLoader;
}

export class DispenserScene {
  constructor(canvas, options = {}) {
    this.canvas = canvas;
    this.isPreview = !!options.preview;
    this.onHotspotsUpdate = options.onHotspotsUpdate || null;
    this.onClearSelection = options.onClearSelection || null;
    this.onReady = options.onReady || null;
    this.disposed = false;
    this.paused = false;
    this.ready = false;
    this.rafId = null;

    this.width = options.width || canvas.clientWidth || window.innerWidth;
    this.height = options.height || canvas.clientHeight || window.innerHeight;
    const env = window.Conrad && window.Conrad.env;
    this.isCoarse = env ? env.isCoarsePointer() : !!(window.matchMedia && window.matchMedia("(pointer: coarse)").matches);

    this.renderer = new THREE.WebGLRenderer({
      canvas: this.canvas,
      antialias: true,
      alpha: true,
      powerPreference: "high-performance",
    });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.isCoarse ? 1.5 : 2));
    this.renderer.setSize(this.width, this.height, false);
    this.renderer.setClearColor(0x000000, 0);
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.05;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(34, this.width / Math.max(1, this.height), 0.05, 20);

    this._buildLighting();
    this._buildStudioEnvironment();

    this.modelRoot = new THREE.Group();
    this.scene.add(this.modelRoot);
    this._buildGroundShadow();

    this.modelUrl = options.modelUrl || "/models/dispenser.glb?v=20261129j";
    this.presets = options.presets || PART_PRESETS;
    this.defaultView = options.defaultView || DEFAULT_VIEW;
    this.previewDist = options.previewDist || (this.defaultView ? this.defaultView.dist : PREVIEW_DIST);

    // Orbit state (damped in RAF)
    const startDist = this.isPreview ? this.previewDist : this.defaultView.dist;
    this.yaw = this.targetYaw = this.defaultView.yaw;
    this.pitch = this.targetPitch = this.defaultView.pitch;
    this.dist = this.targetDist = startDist;
    this.velYaw = 0;
    this.velPitch = 0;
    this.lookAt = new THREE.Vector3(0, LOOK_Y, 0);
    this.targetLookAt = new THREE.Vector3(0, LOOK_Y, 0);
    this._distTween = null;

    this.isDragging = false;
    this._dragMoved = false;
    this._downX = 0;
    this._downY = 0;
    this._autoRotateResumeAt = 0;
    this.lastPointerX = 0;
    this.lastPointerY = 0;
    this.activePointers = new Map();
    this.lastPinchDist = 0;
    this.autoRotate = true;
    this.activePartId = null;

    // Pre-allocated scratch (zero per-frame allocations)
    this._scratchWorld = new THREE.Vector3();
    this._scratchProj = new THREE.Vector3();
    this._scratchCamDir = new THREE.Vector3();
    this._scratchObjDir = new THREE.Vector3();
    this._sceneCache = new Map();
    this._inFlight = new Map();
    this._anchors = {};
    this._partMeshes = [];
    this._raycaster = new THREE.Raycaster();
    this._pointerNDC = new THREE.Vector2();
    this._hotspotStates = Object.keys(this.presets).map((id) => ({ id, x: 0, y: 0, opacity: 0, visible: false }));

    this.clock = new THREE.Clock();
    this._animate = this._animate.bind(this);
    if (!this.isPreview) this._bindInput();
    this._loadModel(this.modelUrl);
    this.rafId = requestAnimationFrame(this._animate);
  }

  // ------------------------------------------------------------ lighting
  _buildLighting() {
    this.scene.add(new THREE.AmbientLight(0xffffff, 0.18));

    this.keyLight = new THREE.DirectionalLight(0xffffff, 1.55);
    this.keyLight.position.set(-1.5, 2.1, -2.0);
    this.scene.add(this.keyLight);

    this.fillLight = new THREE.DirectionalLight(0xf4f6ff, 0.55);
    this.fillLight.position.set(1.8, 0.9, -1.4);
    this.scene.add(this.fillLight);

    this.rimLight = new THREE.DirectionalLight(0xffffff, 0.85);
    this.rimLight.position.set(0.4, 1.6, 2.2);
    this.scene.add(this.rimLight);
  }

  _buildStudioEnvironment() {
    // Procedural soft-box studio: neutral room + bright panels, prefiltered once with PMREM.
    const envScene = new THREE.Scene();
    const wall = (r) => new THREE.MeshBasicMaterial({ color: new THREE.Color(r, r, r), side: THREE.BackSide });
    const floor = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.78, 0.77, 0.72), side: THREE.BackSide });
    const room = new THREE.Mesh(
      new THREE.BoxGeometry(12, 7, 12),
      [wall(0.5), wall(0.5), wall(0.62), floor, wall(0.46), wall(0.46)]
    );
    envScene.add(room);

    const panels = [];
    const addPanel = (w, h, intensity, pos, lookAtPos) => {
      const geo = new THREE.PlaneGeometry(w, h);
      const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color(intensity, intensity, intensity), side: THREE.DoubleSide });
      const m = new THREE.Mesh(geo, mat);
      m.position.set(pos[0], pos[1], pos[2]);
      m.lookAt(lookAtPos[0], lookAtPos[1], lookAtPos[2]);
      envScene.add(m);
      panels.push(m);
    };
    addPanel(5, 3.2, 7.0, [-1.5, 3.2, -2.5], [0, 0, 0]);   // big key box (front-left-top)
    addPanel(1.6, 4.2, 3.0, [4.2, 0.8, -1.5], [0, 0, 0]);   // right strip
    addPanel(4.2, 1.2, 4.5, [0, 2.6, 4.2], [0, 0, 0]);      // rim strip behind
    addPanel(3.0, 1.0, 2.0, [-4.2, 0.2, 1.5], [0, 0, 0]);   // left kicker

    const pmrem = new THREE.PMREMGenerator(this.renderer);
    const rt = pmrem.fromScene(envScene, 0.035);
    this.scene.environment = rt.texture;
    this._envRT = rt;
    pmrem.dispose();

    envScene.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) {
        (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => m.dispose());
      }
    });
  }

  _buildGroundShadow() {
    const c = document.createElement("canvas");
    c.width = c.height = 256;
    const g = c.getContext("2d");
    const grad = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    grad.addColorStop(0.0, "rgba(18,20,24,0.62)");
    grad.addColorStop(0.45, "rgba(18,20,24,0.26)");
    grad.addColorStop(1.0, "rgba(18,20,24,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 256, 256);
    this._shadowTex = new THREE.CanvasTexture(c);
    this._shadowTex.colorSpace = THREE.SRGBColorSpace;

    const makePlane = (sx, sz, opacity, renderOrder) => {
      const mat = new THREE.MeshBasicMaterial({
        map: this._shadowTex, transparent: true, opacity, depthWrite: false, toneMapped: false,
      });
      const mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat);
      mesh.rotation.x = -Math.PI / 2;
      mesh.scale.set(sx, sz, 1);
      mesh.position.set(0, GROUND_Y + 0.0005, 0);
      mesh.renderOrder = renderOrder;
      this.scene.add(mesh);
      return mesh;
    };
    this.shadowWide = makePlane(1.55, 1.0, 0.55, 1);
    this.shadowTight = makePlane(0.86, 0.5, 0.85, 2);
  }

  // --------------------------------------------------------------- model
  _activateCachedModel(entry) {
    for (const item of this._sceneCache.values()) {
      item.scene.visible = false;
    }
    entry.scene.visible = true;
    this.loadedScene = entry.scene;
    this._anchors = entry.anchors;
    this._partMeshes = entry.partMeshes;
    this.loadedScene.updateMatrixWorld(true);
    this._applyCamera();
    this.renderer.render(this.scene, this.camera);
    this.ready = true;
  }

  setVariant(modelUrl, presets, defaultView, previewDist) {
    this.modelUrl = modelUrl;
    this.presets = presets || PART_PRESETS;
    this.defaultView = defaultView || DEFAULT_VIEW;
    this.previewDist = previewDist || this.defaultView.dist;
    this._hotspotStates = Object.keys(this.presets).map((id) => ({ id, x: 0, y: 0, opacity: 0, visible: false }));
    this.activePartId = null;
    if (this._sceneCache.has(modelUrl)) {
      this._activateCachedModel(this._sceneCache.get(modelUrl));
      return Promise.resolve(this);
    }
    return new Promise((resolve) => {
      this._loadModel(modelUrl, () => resolve(this));
    });
  }

  preloadModel(rawUrl) {
    if (!rawUrl || this._sceneCache.has(rawUrl)) return;
    this._loadModel(rawUrl);
  }

  _loadModel(rawUrl, onLoaded) {
    const modelKey = rawUrl || this.modelUrl;
    if (this._sceneCache.has(modelKey)) {
      if (this.modelUrl === modelKey) {
        this._activateCachedModel(this._sceneCache.get(modelKey));
        if (typeof this.onReady === "function") this.onReady(this);
      }
      if (typeof onLoaded === "function") onLoaded(this);
      return;
    }
    if (this._inFlight.has(modelKey)) {
      if (typeof onLoaded === "function") {
        this._inFlight.get(modelKey).push(onLoaded);
      }
      return;
    }
    const callbacks = [];
    if (typeof onLoaded === "function") callbacks.push(onLoaded);
    this._inFlight.set(modelKey, callbacks);

    const flushCallbacks = () => {
      const pending = this._inFlight.get(modelKey) || [];
      this._inFlight.delete(modelKey);
      pending.forEach((cb) => cb(this));
    };

    const dracoLoader = getSharedDracoLoader();
    const gltfLoader = new GLTFLoader();
    gltfLoader.setDRACOLoader(dracoLoader);

    const url = window.qualifyAssetUrl
      ? window.qualifyAssetUrl(modelKey)
      : (modelKey.startsWith("/") ? "." + modelKey : modelKey);

    gltfLoader.load(
      url,
      (gltf) => {
        if (this.disposed) {
          this._disposeObject3D(gltf.scene);
          flushCallbacks();
          return;
        }
        const anchors = {};
        const partMeshes = [];
        this.modelRoot.add(gltf.scene);
        gltf.scene.traverse((obj) => {
          if (obj.name && obj.name.startsWith("Anchor_")) anchors[obj.name] = obj;
          if (obj.isMesh) {
            const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
            const cloned = mats.map((m) => {
              const mm = m.clone();
              mm.envMapIntensity = 1.0;
              mm.userData.baseEmissive = mm.emissive ? mm.emissive.clone() : new THREE.Color(0);
              mm.userData.baseEmissiveIntensity = mm.emissiveIntensity || 0;
              return mm;
            });
            obj.material = Array.isArray(obj.material) ? cloned : cloned[0];
            partMeshes.push(obj);
          }
        });
        const entry = { scene: gltf.scene, anchors, partMeshes };
        this._sceneCache.set(modelKey, entry);

        if (this.modelUrl === modelKey) {
          this._activateCachedModel(entry);
          this.renderer.compile(this.scene, this.camera);
          this.renderer.render(this.scene, this.camera);
        } else {
          gltf.scene.visible = false;
        }
        flushCallbacks();
        if (typeof this.onReady === "function" && this.modelUrl === modelKey) this.onReady(this);
      },
      undefined,
      (err) => {
        console.warn("[dispenser] Failed to load model:", modelKey, err);
        flushCallbacks();
      }
    );
  }

  // --------------------------------------------------------------- input
  _bindInput() {
    this._onPointerDown = (e) => {
      if (this.disposed) return;
      this.activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (this.activePointers.size === 1) {
        this.isDragging = true;
        this._dragMoved = false;
        this._downX = e.clientX;
        this._downY = e.clientY;
        this.lastPointerX = e.clientX;
        this.lastPointerY = e.clientY;
        this.velYaw = 0;
        this.velPitch = 0;
      } else if (this.activePointers.size === 2) {
        this.isDragging = false;
        this.autoRotate = false;
        this.lastPinchDist = this._getPinchDist();
      }
      try { this.canvas.setPointerCapture(e.pointerId); } catch (_) {}
    };

    this._onPointerMove = (e) => {
      if (this.disposed || !this.activePointers.has(e.pointerId)) return;
      this.activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });

      if (this.activePointers.size === 2) {
        const d = this._getPinchDist();
        if (this.lastPinchDist > 0) {
          this._distTween = null;
          this.targetDist = THREE.MathUtils.clamp(this.targetDist + (this.lastPinchDist - d) * 0.004, 0.6, 2.0);
        }
        this.lastPinchDist = d;
        return;
      }
      if (!this.isDragging) return;
      const dx = e.clientX - this.lastPointerX;
      const dy = e.clientY - this.lastPointerY;
      this.lastPointerX = e.clientX;
      this.lastPointerY = e.clientY;

      if (!this._dragMoved && Math.hypot(e.clientX - this._downX, e.clientY - this._downY) > 4) {
        this._dragMoved = true;
        this.autoRotate = false;
      }
      if (!this._dragMoved) return;
      const s = 0.0062;
      this.targetYaw -= dx * s;
      this.targetPitch = THREE.MathUtils.clamp(this.targetPitch + dy * s, -0.7, 0.95);
      this.velYaw = -dx * s * 0.35;
      this.velPitch = dy * s * 0.35;
    };

    this._onPointerUp = (e) => {
      const wasDown = this.activePointers.has(e.pointerId);
      this.activePointers.delete(e.pointerId);
      if (this.activePointers.size < 2) this.lastPinchDist = 0;
      if (this.activePointers.size === 0) {
        this.isDragging = false;
        if (this._dragMoved) {
          this._autoRotateResumeAt = performance.now() + 1800;
        } else if (wasDown && (e.pointerType !== "mouse" || e.button === 0) && this.loadedScene) {
          const rect = this.canvas.getBoundingClientRect();
          if (rect.width > 0 && rect.height > 0) {
            this._pointerNDC.set(
              ((e.clientX - rect.left) / rect.width) * 2 - 1,
              -((e.clientY - rect.top) / rect.height) * 2 + 1
            );
            this._raycaster.setFromCamera(this._pointerNDC, this.camera);
            const hits = this._raycaster.intersectObjects(this._partMeshes, false);
            if (hits.length === 0) {
              if (this.activePartId !== null) {
                this.clearSelection();
                if (typeof this.onClearSelection === "function") this.onClearSelection();
              } else {
                this.autoRotate = true;
                this._autoRotateResumeAt = 0;
              }
            }
          }
        }
      }
    };

    this._onWheel = (e) => {
      if (this.disposed) return;
      e.preventDefault();
      this._distTween = null;
      this.targetDist = THREE.MathUtils.clamp(this.targetDist + e.deltaY * 0.0012, 0.6, 2.0);
    };

    this.canvas.addEventListener("pointerdown", this._onPointerDown);
    window.addEventListener("pointermove", this._onPointerMove);
    window.addEventListener("pointerup", this._onPointerUp);
    window.addEventListener("pointercancel", this._onPointerUp);
    this.canvas.addEventListener("wheel", this._onWheel, { passive: false });
  }

  _getPinchDist() {
    const pts = Array.from(this.activePointers.values());
    if (pts.length < 2) return 0;
    return Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
  }

  // ---------------------------------------------------------- pose / API
  getPose() {
    return { yaw: this.yaw, pitch: this.pitch, dist: this.dist, lookY: this.lookAt.y };
  }

  /** Snap camera (current + targets) to a pose, e.g. to continue another viewer's exact view. */
  setPose(p) {
    this.yaw = this.targetYaw = p.yaw;
    this.pitch = this.targetPitch = p.pitch;
    this.dist = this.targetDist = p.dist;
    this._distTween = null;
    this.velYaw = 0;
    this.velPitch = 0;
  }

  /** Time-based zoom that shares easing/duration with the CSS transition. */
  animateDist(to, ms) {
    this._distTween = { from: this.dist, to, start: performance.now(), dur: Math.max(1, ms) };
  }

  /** Close handoff: keep spinning from the current yaw while pose eases back to the card preview's framing. */
  returnToPreviewPose(previewDist, ms) {
    this.activePartId = null;
    this.autoRotate = true;
    this._autoRotateResumeAt = 0;
    this.velYaw = 0;
    this.velPitch = 0;
    this.targetPitch = this.defaultView.pitch;
    this.targetLookAt.set(0, LOOK_Y, 0);
    this._updatePartHighlights(null);
    this.animateDist(previewDist || this.previewDist, ms);
  }

  renderFrame() {
    if (this.disposed) return;
    this._applyCamera();
    this.renderer.render(this.scene, this.camera);
    this._projectHotspots();
  }

  focusPart(partId) {
    const preset = this.presets[partId];
    if (!preset) return;
    this.activePartId = partId;
    this.autoRotate = false;
    this._autoRotateResumeAt = 0;
    this._distTween = null;
    this.velYaw = 0;
    this.velPitch = 0;
    this.targetYaw = this._nearestYaw(preset.yaw);
    this.targetPitch = preset.pitch;
    this.targetDist = preset.dist;
    const anchor = this._anchors[preset.anchor];
    if (anchor) {
      anchor.getWorldPosition(this._scratchWorld);
      this.targetLookAt.set(this._scratchWorld.x * 0.4, LOOK_Y + (this._scratchWorld.y - LOOK_Y) * 0.4, this._scratchWorld.z * 0.4);
    } else {
      this.targetLookAt.set(0, LOOK_Y, 0);
    }
    this._updatePartHighlights(preset.mesh);
  }

  clearSelection() {
    this.activePartId = null;
    this.autoRotate = true;
    this._autoRotateResumeAt = 0;
    this._distTween = null;
    this.velYaw = 0;
    this.velPitch = 0;
    this.targetPitch = this.defaultView.pitch;
    this.targetDist = this.defaultView.dist;
    this.targetLookAt.set(0, LOOK_Y, 0);
    this._updatePartHighlights(null);
  }

  resetView() {
    this.activePartId = null;
    this.autoRotate = true;
    this._distTween = null;
    this.velYaw = 0;
    this.velPitch = 0;
    this.targetYaw = this._nearestYaw(this.defaultView.yaw);
    this.targetPitch = this.defaultView.pitch;
    this.targetDist = this.defaultView.dist;
    this.targetLookAt.set(0, LOOK_Y, 0);
    this._updatePartHighlights(null);
  }

  /** Equivalent angle closest to the current yaw so focus/reset never spins the long way round. */
  _nearestYaw(target) {
    const TAU = Math.PI * 2;
    return target + Math.round((this.targetYaw - target) / TAU) * TAU;
  }

  _updatePartHighlights(prefix) {
    for (let i = 0; i < this._partMeshes.length; i++) {
      const mesh = this._partMeshes[i];
      const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      const on = !!(prefix && mesh.name && mesh.name.startsWith(prefix));
      for (let j = 0; j < mats.length; j++) {
        const m = mats[j];
        if (!m || !m.emissive) continue;
        if (on) {
          m.emissive.setHex(0x1d4a5e);
          m.emissiveIntensity = Math.max(m.userData.baseEmissiveIntensity || 0, 0.5);
        } else {
          m.emissive.copy(m.userData.baseEmissive);
          m.emissiveIntensity = m.userData.baseEmissiveIntensity || 0;
        }
      }
    }
  }

  setSize(w, h) {
    if (this.disposed || !w || !h) return;
    this.width = w;
    this.height = h;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.isCoarse ? 1.5 : 2));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  setPaused(paused) {
    if (this.disposed) return;
    const next = !!paused;
    if (this.paused === next) return;
    this.paused = next;
    if (next) {
      if (this.rafId) { cancelAnimationFrame(this.rafId); this.rafId = null; }
    } else if (!this.rafId) {
      this.clock.getDelta();
      this.rafId = requestAnimationFrame(this._animate);
    }
  }

  // ---------------------------------------------------------------- loop
  _applyCamera() {
    const cosP = Math.cos(this.pitch);
    this.camera.position.set(
      this.lookAt.x + this.dist * cosP * Math.sin(this.yaw),
      this.lookAt.y + this.dist * Math.sin(this.pitch),
      this.lookAt.z + this.dist * cosP * Math.cos(this.yaw)
    );
    this.camera.lookAt(this.lookAt);
  }

  _animate() {
    if (this.disposed || this.paused) {
      this.rafId = null;
      return;
    }
    const dt = Math.min(this.clock.getDelta(), 0.05);
    const damp = 1 - Math.exp(-9.0 * dt);

    if (!this.isDragging) {
      if (!this.autoRotate && !this.activePartId && this._autoRotateResumeAt && performance.now() >= this._autoRotateResumeAt) {
        this.autoRotate = true;
        this._autoRotateResumeAt = 0;
      }
      if (Math.abs(this.velYaw) > 0.0001 || Math.abs(this.velPitch) > 0.0001) {
        this.targetYaw += this.velYaw;
        this.targetPitch = THREE.MathUtils.clamp(this.targetPitch + this.velPitch, -0.7, 0.95);
        this.velYaw *= 0.9;
        this.velPitch *= 0.9;
      } else if (this.autoRotate) {
        // Rotate target and current together so auto-rotation is perfectly constant-speed
        const step = 0.16 * dt;
        this.targetYaw += step;
        this.yaw += step;
      }
    }

    this.yaw += (this.targetYaw - this.yaw) * damp;
    this.pitch += (this.targetPitch - this.pitch) * damp;
    if (this._distTween) {
      const t = Math.min(1, (performance.now() - this._distTween.start) / this._distTween.dur);
      this.dist = this._distTween.from + (this._distTween.to - this._distTween.from) * easeInOutCubic(t);
      this.targetDist = this.dist;
      if (t >= 1) this._distTween = null;
    } else {
      this.dist += (this.targetDist - this.dist) * damp;
    }
    this.lookAt.lerp(this.targetLookAt, damp);

    this._applyCamera();
    this.renderer.render(this.scene, this.camera);
    this._projectHotspots();
    this.rafId = requestAnimationFrame(this._animate);
  }

  _projectHotspots() {
    if (!this.onHotspotsUpdate || !this.loadedScene) return;
    this.camera.getWorldDirection(this._scratchCamDir);
    let idx = 0;
    for (const id in this.presets) {
      const state = this._hotspotStates[idx++];
      if (!state) break;
      const anchor = this._anchors[this.presets[id].anchor];
      if (!anchor) { state.visible = false; continue; }
      anchor.getWorldPosition(this._scratchWorld);
      this._scratchProj.copy(this._scratchWorld).project(this.camera);
      this._scratchObjDir.copy(this._scratchWorld).normalize();
      const facing = -this._scratchObjDir.dot(this._scratchCamDir);
      const inFront = this._scratchProj.z > -1 && this._scratchProj.z < 1;
      state.x = (this._scratchProj.x * 0.5 + 0.5) * this.width;
      state.y = (-this._scratchProj.y * 0.5 + 0.5) * this.height;
      state.visible = inFront;
      state.opacity = inFront ? THREE.MathUtils.clamp(0.5 + facing * 0.6, 0.3, 1.0) : 0;
    }
    this.onHotspotsUpdate(this._hotspotStates);
  }

  // ------------------------------------------------------------- dispose
  _disposeObject3D(root) {
    if (!root) return;
    const geos = new Set();
    const mats = new Set();
    root.traverse((obj) => {
      if (obj.geometry) geos.add(obj.geometry);
      if (obj.material) (Array.isArray(obj.material) ? obj.material : [obj.material]).forEach((m) => mats.add(m));
    });
    geos.forEach((g) => g.dispose());
    mats.forEach((m) => {
      for (const k in m) if (m[k] && m[k].isTexture && m[k] !== this._envRT?.texture) m[k].dispose();
      m.dispose();
    });
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    if (this.rafId) { cancelAnimationFrame(this.rafId); this.rafId = null; }
    if (!this.isPreview) {
      this.canvas.removeEventListener("pointerdown", this._onPointerDown);
      window.removeEventListener("pointermove", this._onPointerMove);
      window.removeEventListener("pointerup", this._onPointerUp);
      window.removeEventListener("pointercancel", this._onPointerUp);
      this.canvas.removeEventListener("wheel", this._onWheel);
    }
    this._disposeObject3D(this.scene);
    if (this._shadowTex) this._shadowTex.dispose();
    if (this._envRT) this._envRT.dispose();
    this.renderer.dispose();
    this._sceneCache.clear();
    this._inFlight.clear();
    this._anchors = {};
    this._partMeshes = [];
  }
}
