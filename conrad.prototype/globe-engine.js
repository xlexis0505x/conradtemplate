/**
 * Conrad Prototype — Seabed Contract Globe
 *
 * - Loads models/globe.glb (Draco) built by scripts/build_globe.py (ocean sphere + dotted land)
 * - Region markers (ring + core) are children of the globe, so they ride the rotation
 * - Damped yaw/pitch/dist camera state in the RAF loop, inertial drag, idle auto-rotate
 * - focusRegion(id) eases the globe to face a region; clearSelection() resumes drift
 * - Zero per-frame allocations; paused when off-screen; full dispose
 */

import * as THREE from "./assets/js/lib/three.module.js";
import { GLTFLoader } from "./assets/js/lib/GLTFLoader.js";
import { DRACOLoader } from "./assets/js/lib/DRACOLoader.js";

const TAU = Math.PI * 2;
const DEFAULT_VIEW = { lng: -150, lat: 14, dist: 5.0 };
const FOCUS_DIST = 4.2;
const ACCENT = 0x01b1c7;

const wrapPi = (a) => {
  a = (a + Math.PI) % TAU;
  if (a < 0) a += TAU;
  return a - Math.PI;
};

// lat/lng (deg) -> three.js position on unit sphere (matches glTF export of Blender Z-up)
const latLngToVec = (lat, lng, r, out) => {
  const la = (lat * Math.PI) / 180;
  const lo = (lng * Math.PI) / 180;
  return out.set(r * Math.cos(la) * Math.cos(lo), r * Math.sin(la), -r * Math.cos(la) * Math.sin(lo));
};

export class GlobeScene {
  /**
   * @param {HTMLCanvasElement} canvas
   * @param {{regions:{id:string,lat:number,lng:number}[], modelUrl?:string,
   *          onSelect?:Function, onHover?:Function, onClear?:Function, onReady?:Function}} options
   */
  constructor(canvas, options = {}) {
    this.canvas = canvas;
    this.regions = options.regions || [];
    this.onSelect = options.onSelect || null;
    this.onHover = options.onHover || null;
    this.onClear = options.onClear || null;
    this.onReady = options.onReady || null;
    this.modelUrl = options.modelUrl || "/models/globe.glb?v=20261129a";
    this.disposed = false;
    this.paused = false;
    this.ready = false;
    this.rafId = null;
    const env = window.Conrad && window.Conrad.env;
    this.reduceMotion = env ? env.prefersReducedMotion() : !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    this.isCoarse = env ? env.isCoarsePointer() : !!(window.matchMedia && window.matchMedia("(pointer: coarse)").matches);

    this.width = canvas.clientWidth || 800;
    this.height = canvas.clientHeight || 600;

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.isCoarse ? 1.5 : 2));
    this.renderer.setSize(this.width, this.height, false);
    this.renderer.setClearColor(0x000000, 0);
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.92;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(30, this.width / Math.max(1, this.height), 0.1, 30);

    this._buildLighting();
    this._buildEnvironment();

    // Globe pivot: rotation.y = yaw (longitude), rotation.x = pitch (latitude)
    this.globe = new THREE.Group();
    this.globe.rotation.order = "XYZ";
    this.scene.add(this.globe);
    this._buildGraticule();
    this._buildRim();
    this._buildMarkers();

    // Camera state (damped in RAF). yaw/pitch describe the lng/lat that faces the camera.
    this.yaw = this.targetYaw = -Math.PI / 2 - (DEFAULT_VIEW.lng * Math.PI) / 180;
    this.pitch = this.targetPitch = (DEFAULT_VIEW.lat * Math.PI) / 180;
    this.dist = this.targetDist = DEFAULT_VIEW.dist + 1.2; // starts pulled back, eases in
    this.targetDist = DEFAULT_VIEW.dist;
    this.velYaw = 0;
    this.velPitch = 0;

    this.activeId = null;
    this.hoverId = null;
    this.isDragging = false;
    this._dragMoved = false;
    this._downX = 0;
    this._downY = 0;
    this._lastX = 0;
    this._lastY = 0;
    this._resumeAt = 0;
    this._introT = 0;

    // Pre-allocated scratch
    this._v = new THREE.Vector3();
    this._raycaster = new THREE.Raycaster();
    this._ndc = new THREE.Vector2();

    this.clock = new THREE.Clock();
    this._animate = this._animate.bind(this);
    this._bindInput();
    this._bindResize();
    this._loadModel();
    this.rafId = requestAnimationFrame(this._animate);
  }

  // ------------------------------------------------------------ build
  _buildLighting() {
    this.scene.add(new THREE.AmbientLight(0xffffff, 0.1));
    const key = new THREE.DirectionalLight(0xffffff, 1.5);
    key.position.set(-2.2, 2.0, 3.0);
    this.scene.add(key);
    const fill = new THREE.DirectionalLight(0xdfe9ff, 0.7);
    fill.position.set(2.6, 0.4, 1.8);
    this.scene.add(fill);
    const rim = new THREE.DirectionalLight(0xffffff, 0.9);
    rim.position.set(1.0, 1.6, -3.0);
    this.scene.add(rim);
  }

  _buildEnvironment() {
    // Small soft-box studio, prefiltered once and disposed (same approach as the dispenser viewer)
    const envScene = new THREE.Scene();
    const wall = (r) => new THREE.MeshBasicMaterial({ color: new THREE.Color(r, r, r), side: THREE.BackSide });
    envScene.add(new THREE.Mesh(new THREE.BoxGeometry(12, 7, 12), [wall(0.3), wall(0.3), wall(0.4), wall(0.22), wall(0.28), wall(0.28)]));
    const addPanel = (w, h, i, pos) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(i, i, i), side: THREE.DoubleSide }));
      m.position.set(pos[0], pos[1], pos[2]);
      m.lookAt(0, 0, 0);
      envScene.add(m);
    };
    addPanel(5, 3.2, 6.0, [-2.0, 3.0, 3.5]);
    addPanel(1.6, 4.2, 2.5, [4.2, 0.6, 1.5]);
    addPanel(4.2, 1.2, 3.5, [0, 2.6, -4.2]);
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    this._envRT = pmrem.fromScene(envScene, 0.035);
    this.scene.environment = this._envRT.texture;
    pmrem.dispose();
    envScene.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => m.dispose());
    });
  }

  _buildGraticule() {
    const pts = [];
    const v = new THREE.Vector3();
    const R = 1.0015;
    const seg = (lat0, lng0, lat1, lng1) => {
      latLngToVec(lat0, lng0, R, v);
      pts.push(v.x, v.y, v.z);
      latLngToVec(lat1, lng1, R, v);
      pts.push(v.x, v.y, v.z);
    };
    for (let lat = -60; lat <= 60; lat += 30) for (let lng = -180; lng < 180; lng += 6) seg(lat, lng, lat, lng + 6);
    for (let lng = -180; lng < 180; lng += 30) for (let lat = -84; lat < 84; lat += 6) seg(lat, lng, lat + 6, lng);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    this.graticule = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.07, depthWrite: false }));
    this.graticule.renderOrder = 2;
    this.globe.add(this.graticule);
  }

  _buildRim() {
    // Soft atmospheric edge: back-face fresnel in the site's accent teal. Added to scene, not globe.
    const mat = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: THREE.BackSide,
      blending: THREE.AdditiveBlending,
      uniforms: { uColor: { value: new THREE.Color(ACCENT) } },
      vertexShader: "varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }",
      fragmentShader: "uniform vec3 uColor; varying vec3 vN; varying vec3 vV; void main(){ float f = pow(clamp(1.0 - abs(dot(vN, vV)), 0.0, 1.0), 3.2); gl_FragColor = vec4(uColor, f * 0.32); }",
    });
    this.rim = new THREE.Mesh(new THREE.SphereGeometry(1.07, 64, 48), mat);
    this.rim.renderOrder = 1;
    this.scene.add(this.rim);
  }

  _buildMarkers() {
    this.markers = new Map();
    this._hitMeshes = [];
    const ringGeo = new THREE.RingGeometry(0.026, 0.032, 40);
    const haloGeo = new THREE.RingGeometry(0.032, 0.042, 40);
    const coreGeo = new THREE.CircleGeometry(0.013, 24);
    const hitGeo = new THREE.SphereGeometry(0.085, 10, 8);
    this._markerGeos = [ringGeo, haloGeo, coreGeo, hitGeo];
    const up = new THREE.Vector3(0, 0, 1);

    this.regions.forEach((r) => {
      const group = new THREE.Group();
      const n = latLngToVec(r.lat, r.lng, 1, new THREE.Vector3());
      group.position.copy(n).multiplyScalar(1.004);
      group.quaternion.setFromUnitVectors(up, n);

      const mk = (geo, color, opacity, order) => {
        const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide }));
        m.renderOrder = order;
        group.add(m);
        return m;
      };
      const core = mk(coreGeo, 0xf1f0ea, 1, 20);
      const ring = mk(ringGeo, 0xf1f0ea, 0.9, 20);
      const halo = mk(haloGeo, ACCENT, 0, 19);
      const hit = new THREE.Mesh(hitGeo, new THREE.MeshBasicMaterial({ visible: false }));
      hit.userData.regionId = r.id;
      group.add(hit);
      this._hitMeshes.push(hit);
      this.globe.add(group);
      this.markers.set(r.id, { group, core, ring, halo, hit, sel: 0, hov: 0, vis: 0, lat: r.lat, lng: r.lng });
    });
  }

  _loadModel() {
    const draco = new DRACOLoader();
    draco.setDecoderPath(window.qualifyAssetUrl ? window.qualifyAssetUrl("/draco/") : "./draco/");
    const loader = new GLTFLoader();
    loader.setDRACOLoader(draco);
    const url = window.qualifyAssetUrl ? window.qualifyAssetUrl(this.modelUrl) : this.modelUrl.startsWith("/") ? "." + this.modelUrl : this.modelUrl;
    loader.load(
      url,
      (gltf) => {
        draco.dispose();
        if (this.disposed) {
          this._disposeObject3D(gltf.scene);
          return;
        }
        gltf.scene.traverse((o) => {
          if (o.isMesh) {
            o.material.envMapIntensity = o.name === "Ocean" ? 0.3 : 0.45;
            o.renderOrder = o.name === "Ocean" ? 0 : 1;
          }
        });
        // anchors are authored for tooling; markers use region lat/lng directly
        this.globe.add(gltf.scene);
        this.model = gltf.scene;
        this.renderer.compile(this.scene, this.camera);
        this.ready = true;
        this._introT = 0;
        if (this.onReady) this.onReady(this);
      },
      undefined,
      (err) => {
        console.warn("[globe] Failed to load model", err);
        draco.dispose();
      }
    );
  }

  // ------------------------------------------------------------ input
  _bindInput() {
    const c = this.canvas;
    this._onDown = (e) => {
      if (this.disposed) return;
      this.isDragging = true;
      this._dragMoved = false;
      this._downX = this._lastX = e.clientX;
      this._downY = this._lastY = e.clientY;
      this.velYaw = this.velPitch = 0;
      try { c.setPointerCapture(e.pointerId); } catch (_) { /* ignore */ }
    };
    this._onMove = (e) => {
      if (this.disposed) return;
      if (!this.isDragging) {
        this._hover(e);
        return;
      }
      const dx = e.clientX - this._lastX;
      const dy = e.clientY - this._lastY;
      this._lastX = e.clientX;
      this._lastY = e.clientY;
      if (Math.abs(e.clientX - this._downX) + Math.abs(e.clientY - this._downY) > 6) this._dragMoved = true;
      if (!this._dragMoved) return;
      const k = 0.0042 * (this.dist / 5.0);
      this.targetYaw += dx * k;
      this.targetPitch = Math.max(-1.15, Math.min(1.15, this.targetPitch + dy * k));
      this.velYaw = dx * k;
      this.velPitch = 0;
      this._resumeAt = performance.now() + 3200;
    };
    this._onUp = (e) => {
      if (this.disposed) return;
      const wasDrag = this._dragMoved;
      this.isDragging = false;
      try { c.releasePointerCapture(e.pointerId); } catch (_) { /* ignore */ }
      if (wasDrag) return;
      const id = this._pick(e);
      if (id) {
        if (this.onSelect) this.onSelect(id);
      } else if (this.activeId && this.onClear) {
        this.onClear();
      }
    };
    this._onLeave = () => {
      if (this.hoverId) this._setHover(null, 0, 0);
    };
    c.addEventListener("pointerdown", this._onDown);
    c.addEventListener("pointermove", this._onMove);
    c.addEventListener("pointerup", this._onUp);
    c.addEventListener("pointercancel", this._onUp);
    c.addEventListener("pointerleave", this._onLeave);
  }

  _pick(e) {
    const rect = this.canvas.getBoundingClientRect();
    this._ndc.set(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
    this._raycaster.setFromCamera(this._ndc, this.camera);
    const hits = this._raycaster.intersectObjects(this._hitMeshes, false);
    for (let i = 0; i < hits.length; i++) {
      const id = hits[i].object.userData.regionId;
      const m = this.markers.get(id);
      if (m && m.vis > 0.35) return id; // ignore markers on the far side
    }
    return null;
  }

  _hover(e) {
    if (this.isCoarse) return;
    const id = this._pick(e);
    if (id !== this.hoverId) this._setHover(id, e.clientX, e.clientY);
    else if (id && this.onHover) this.onHover(id, e.clientX, e.clientY);
  }

  _setHover(id, x, y) {
    this.hoverId = id;
    this.canvas.style.cursor = id ? "pointer" : "";
    if (this.onHover) this.onHover(id, x, y);
  }

  _bindResize() {
    if (typeof ResizeObserver === "undefined") return;
    this._ro = new ResizeObserver(() => {
      const w = this.canvas.clientWidth;
      const h = this.canvas.clientHeight;
      if (w && h && (w !== this.width || h !== this.height)) this.setSize(w, h);
    });
    this._ro.observe(this.canvas);
  }

  setSize(w, h) {
    this.width = w;
    this.height = h;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / Math.max(1, h);
    // keep the whole globe in frame on narrow canvases
    this.camera.fov = this.camera.aspect < 0.9 ? 38 : 30;
    this.camera.updateProjectionMatrix();
  }

  // ------------------------------------------------------------ control
  focusRegion(id) {
    const m = this.markers.get(id);
    if (!m) return;
    this.activeId = id;
    const ty = -Math.PI / 2 - (m.lng * Math.PI) / 180;
    this.targetYaw = this.yaw + wrapPi(ty - this.yaw);
    this.targetPitch = (m.lat * Math.PI) / 180;
    this.targetDist = FOCUS_DIST;
    this.velYaw = 0;
    this._resumeAt = Infinity;
  }

  clearSelection() {
    this.activeId = null;
    this.targetDist = DEFAULT_VIEW.dist;
    this.targetPitch = Math.max(-0.5, Math.min(0.5, this.targetPitch)) * 0.6 + 0.08;
    this._resumeAt = performance.now() + 900;
  }

  setPaused(p) {
    if (this.disposed || p === this.paused) return;
    this.paused = p;
    if (p) {
      if (this.rafId) cancelAnimationFrame(this.rafId);
      this.rafId = null;
    } else if (!this.rafId) {
      this.clock.getDelta();
      this.rafId = requestAnimationFrame(this._animate);
    }
  }

  // ------------------------------------------------------------ loop
  _animate() {
    if (this.disposed || this.paused) return;
    this.rafId = requestAnimationFrame(this._animate);
    const dt = Math.min(0.05, this.clock.getDelta());
    const now = performance.now();

    // idle drift (west->east), disabled for reduced motion / selection / recent interaction
    if (!this.isDragging && !this.activeId && !this.reduceMotion && now > this._resumeAt) {
      this.targetYaw += dt * 0.06;
    }
    if (!this.isDragging && Math.abs(this.velYaw) > 1e-5) {
      this.targetYaw += this.velYaw;
      this.velYaw *= Math.pow(0.9, dt * 60);
    }

    const k = 1 - Math.exp(-dt * (this.activeId ? 5.5 : 7));
    this.yaw += (this.targetYaw - this.yaw) * k;
    this.pitch += (this.targetPitch - this.pitch) * k;
    this.dist += (this.targetDist - this.dist) * (1 - Math.exp(-dt * 4.2));

    this.globe.rotation.y = this.yaw;
    this.globe.rotation.x = this.pitch;
    this.camera.position.set(0, 0, this.dist);
    this.camera.lookAt(0, 0, 0);

    this._updateMarkers(dt, now);
    this.renderer.render(this.scene, this.camera);
  }

  _updateMarkers(dt, now) {
    const kf = 1 - Math.exp(-dt * 9);
    const pulse = 0.5 + 0.5 * Math.sin(now * 0.0036);
    this.markers.forEach((m, id) => {
      m.group.getWorldPosition(this._v);
      // normalised world position == outward normal; z>0 faces the camera
      const facing = this._v.z / this._v.length();
      const visT = Math.max(0, Math.min(1, (facing - 0.06) / 0.28));
      m.vis += (visT - m.vis) * kf;
      m.sel += ((id === this.activeId ? 1 : 0) - m.sel) * kf;
      m.hov += ((id === this.hoverId ? 1 : 0) - m.hov) * kf;
      const s = 1 + m.sel * 0.35 + m.hov * 0.2;
      m.core.scale.setScalar(s);
      m.ring.scale.setScalar(s);
      m.core.material.opacity = m.vis;
      m.ring.material.opacity = m.vis * (0.55 + 0.45 * Math.max(m.sel, m.hov));
      m.core.material.color.setHex(m.sel > 0.5 ? ACCENT : 0xf1f0ea);
      m.halo.material.opacity = m.vis * m.sel * (0.12 + 0.3 * pulse);
      m.halo.scale.setScalar(1 + m.sel * (0.18 + 0.55 * pulse));
      m.hit.visible = m.vis > 0.35;
    });
  }

  // ------------------------------------------------------------ dispose
  _disposeObject3D(root) {
    root.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => {
        for (const key in m) if (m[key] && m[key].isTexture) m[key].dispose();
        m.dispose();
      });
    });
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    if (this.rafId) cancelAnimationFrame(this.rafId);
    this.rafId = null;
    const c = this.canvas;
    c.removeEventListener("pointerdown", this._onDown);
    c.removeEventListener("pointermove", this._onMove);
    c.removeEventListener("pointerup", this._onUp);
    c.removeEventListener("pointercancel", this._onUp);
    c.removeEventListener("pointerleave", this._onLeave);
    if (this._ro) this._ro.disconnect();
    this._disposeObject3D(this.scene);
    if (this._markerGeos) this._markerGeos.forEach((g) => g.dispose());
    if (this._envRT) this._envRT.dispose();
    this.renderer.dispose();
    if (this.renderer.forceContextLoss) this.renderer.forceContextLoss();
  }
}
