# Agent Guidelines & Repository Instructions

This document provides complete onboarding context, guardrails, architecture notes, and 3D WebGL/modelling lessons for AI coding agents (Antigravity, Jules, Copilot, SWE agents) working in this repository.

---

## 1. Repository Map & What's Going On

This workspace hosts the **Conrad Challenge Prototype** (*Energy & Environment*: Deep-Sea Mining Sediment Plume Acoustic Suppression & Ternary Bio-Composite Mitigation) along with a separately cloned reference site:

- **`conrad.prototype/` — Primary Platform (Active):**
  - Client-side SPA with dual-edition branding, real-time Three.js WebGL 3D scrubbers (`bio-relay-engine.js`, `janus-engine.js`), interactive diagonal conveyor (`js/conrad-about.js`), technical spec matrix (`js/conrad-tech.js`), and 3-tier deployment pricing (`js/conrad-biz.js`).
  - **Global Edition:** Branded as **DRUNKEAST** (default on port `8087`).
  - **China Edition:** Branded as **POSEIDON** (toggled via header/footer edition pill, `/?edition=china`, `/cn/`, `--china`, or port `8088`).
- **`CONRAD_DRUNKEAST_WEBSITE/` — Separate Cloned Repo (Reference / Independent):**
  - Cloned from `https://github.com/JJZHANG0/CONRAD_DRUNKEAST_WEBSITE` into its own subfolder (with its own `.git`).
  - Independent React + Vite + Three.js multi-page static site under `CONRAD_DRUNKEAST_WEBSITE/app/` (`npm ci && npm run dev` with Node 22.13+).
  - **Do not** merge, modify, or push this folder unless explicitly instructed by the user.
- **`conrad website info/`:** Source design assets, logos, and business/innovation briefs.
- **`scripts/`:** Automated test runner (`test.sh`) and Blender 5 offline render script (`render_cinema_v2.py`).
- **`tests/`:** Pytest + Playwright end-to-end suite (`test_routing.py`, `test_interactive.py`, `test_editions.py`, `test_perf_health.py`, `test_server_fallback.py`, `test_server_video_range.py`, `test_ui_cleanups.py`).
- **`start.py`:** Multi-site local launcher (serves `conrad.prototype` on port `8087`).

### ⚠️ Strict Domain Boundary
- This is **NOT** a military defense contractor site. The legacy Anduril codebase has been permanently transitioned to deep-sea marine conservation.
- **DO NOT** resurrect deleted drone models, weapons systems, airframe specs, or military terminology.
- Active technical tabs on `/technology`: `all`, `chassis`, `dosing`, `sensing`, `materials`, `interfaces`.

---

## 2. Core Platform Architecture (`conrad.prototype/`)

1. **SPA Routing & Subpath Normalization:**
   - `index.html` defines `window.getAppPath()`, `window.CONRAD_BASE_PATH`, and `qualifyAssetUrl()` to support local root (`/`), China subpath (`/cn/`), and GitHub Pages subpaths (`/conradtemplate/` and `/conradtemplate/cn/`).
   - `js/conrad-router.js` coordinates route transitions, mounts/unmounts page modules, and caches root DOM containers (`cachedHomeTrack`, `cachedTechSpec`, `cachedBizDoctrine`, `cachedAboutTrack`) to avoid repeated DOM queries.
   - Scroll restoration is forced to `manual` and reset to `(0, 0)` on load/refresh in `index.html`.
   - Script execution order in `index.html` is critical—keep `conrad-bio-relay.js` and subpath detection prioritized so China edition (`/cn/`) mounts reliably.
2. **Content & Edition System:**
   - Edition data lives in `js/content/` (`conrad-content.js`, `global.js`, `china.js`) and root JSON files (`index.json`, `cn.json`, `technology.json`, `business.json`, `about.json`).
   - `server.py` injects `window.CONRAD_EDITION="china"` into HTML responses when started with `--china` or on port `8088`.
3. **Three.js Module Loading:**
   - Uses local ES module libraries (`./assets/js/lib/three.module.js`, `GLTFLoader.js`, `DRACOLoader.js`) mapped via `<script type="importmap">` in `index.html`, with Draco WASM decoders in `conrad.prototype/draco/`.

---

## 3. Server & Security Standards

1. **Local Development Server:**
   - Always run the project using `python3 conrad.prototype/server.py <port>` (default `8087` for Global, `8088` or `--china` for China edition).
   - Do **not** use `python3 -m http.server`: it lacks SPA route fallback for `/technology`, `/business`, and `/about`, lacks `/cn/` & `/conradtemplate/` path stripping, and lacks Byte-Range (`206`) streaming.
   - Note: `server.py` gracefully returns `200 OK` empty payloads for any legacy `.mp4`/`.webm` requests whose files were removed.
2. **Security & CORS:**
   - Dev servers must strictly validate `Origin` against `localhost` and `127.0.0.1` (and authorized hosts). Never reintroduce wildcard `Access-Control-Allow-Origin: *`.
   - Never interpolate unescaped user or dynamic route strings into `innerHTML`. Use `textContent` or `document.createElement()`.

---

## 4. 3D WebGL & Modelling Knowledge Base

### Active 3D Engines & Assets
- **`bio-relay-engine.js` (`BioRelayScene`, mounted by `js/conrad-bio-relay.js`):**
  - Primary 120 FPS Three.js WebGL scrubber replacing legacy pre-rendered `.mp4` and 120-frame `.webp` sequences.
  - Visualizes 4 scientifically grounded flocculation stages:
    1. **01:** Chitosan polymer bridging & amino-group charge neutralisation in 35 ppt seawater
    2. **02:** Gelatinised plant-starch adsorption & shear reinforcement
    3. **03:** Fine-grained bentonite clay lamellae incorporation & pore-water expulsion
    4. **04:** Compacted floc settling onto the abyssal seabed & deposit stability
- **`janus-engine.js` (`JanusScene`, mounted via `js/conrad-janus.js`):**
  - Loads `models/reactor.glb` with `DRACOLoader`, applies custom `onBeforeCompile` shader wipe/glow patches, and renders an `InstancedMesh` globe (`data/us_population_points.json`).
- **3D Models (`conrad.prototype/models/`):** `reactor.glb`, `seabed.glb`, `mineral_grains.glb`, `labels.glb`.

### WebGL Smoothness & Performance Standards
1. **In-Place Buffer Updates (Zero GC Churn):**
   - Never instantiate `BufferGeometry`, `TubeGeometry`, `Vector3`, `Matrix4`, or materials inside `requestAnimationFrame` or scroll handlers.
   - Pre-allocate typed arrays (`Float32Array`) and reusable scratch objects (`dummy`, `_tubeP`, `_tubeT`, etc.) at initialization. Mutate existing buffers in-place and set `.needsUpdate = true`.
2. **Temporal Frame Continuity & Parallel Transport:**
   - For procedural curves and dynamic polymer strands (e.g., chitosan helices), never compute initial Frenet frames using static axis thresholds across frames—that causes rotational snaps/flashing.
   - Implement **parallel transport** across ticks by caching `prevStartT` and `startN`, rotating the normal by the angular delta between tangents, and projecting orthogonally.
3. **High-Framerate PBR Shader Optimization:**
   - Avoid expensive real-time physical transmission/refraction (`transmission`, `ior`, `thickness`) on high-vertex dynamic geometry.
   - Emulate organic polymer/hydrogel coatings using lightweight `clearcoat` (`0.5–0.7`) and `clearcoatRoughness` (`0.1–0.2`) to sustain 120 FPS.
   - Mineral silicates like bentonite clay must be matte (`metalness: 0.0`, `roughness: ~0.35`), never metallic or gem-like.
4. **Transparent Mesh Depth Ordering:**
   - Explicitly assign `renderOrder` on layered transparent meshes and 3D overlays (e.g., `flocMesh.renderOrder = 10`, 3D label/HUD layers at `49–50`) to prevent depth-sorting conflicts and alpha flickering.
5. **Decoupled Scroll & Continuous RAF Damping:**
   - Decouple scroll listeners from rendering. Store normalized target progress and smoothly interpolate (`lerp`, `smoothStep`, exponential decay damping) inside the continuous RAF loop.
6. **Shader Warmup, Mobile Throttling & Clean Disposal:**
   - Warm up shaders once assets settle using a `1×1` `WebGLRenderTarget` pass to avoid first-scroll hitching.
   - Cap `pixelRatio` (`<= 2` desktop, `<= 1.5` coarse/mobile pointers) and throttle shadow map updates on mobile.
   - Keep one active WebGL runtime per section/view; on unmount, cancel RAF, stop `AnimationMixer` actions, and dispose geometries, materials, textures, and the renderer.
7. **GLB Optimization & Blender 5 Offline Rendering (`scripts/render_cinema_v2.py`):**
   - Keep `.glb` assets minimal (e.g., `mineral_grains.glb` was reduced to ~1.7 KB) and prefer `InstancedMesh` over duplicated meshes.
   - In Blender 5 scripts: use the `channelbag` API for F-Curve noise (not legacy `fcurves`), use Hook empties for Bezier curve noise so `apply_brownian_noise` doesn't break handles, enable `use_raytracing = True` on EEVEE Next with `compositing_node_group`, and keep ambient seawater salt ions visible throughout rather than blinking them out.

---

## 5. Git Hygiene & Repository Cleanliness

1. **No Scratch Commits:**
   - **NEVER** commit temporary files, pid files, patch files, or scratch scripts (`*.pid`, `*.patch`, `*.orig`, `fix.sh`, `test_*.sh`, `server.pid`).
   - Do **NOT** commit large binary media assets (`.mp4`, `.webm`, `.bin`, `.glb`) into git unless explicitly requested.
2. **Preserve Trimmed Manifests in `index.html`:**
   - `conrad.prototype/index.html` was deliberately pruned of 40KB+ of legacy Anduril JSON state (`ssgSiteSettings`, legacy asset blobs). **DO NOT** re-paste or restore legacy sanity/asset manifests into `index.html`.
3. **Avoid Duplicate PRs & Unrequested Pushes:**
   - Check `git log` and `main` before implementing changes. Do not push to remote unless explicitly requested by the user.

---

## 6. Testing & Verification Gate

Before committing or submitting any PR:
1. Run the automated test runner:
   ```bash
   bash ./scripts/test.sh
   ```
   *(Automatically starts `conrad.prototype/server.py 8087` if port `8087` is free, then runs `python3 -m pytest tests/`.)*
2. Verify all pytest and Playwright tests pass (routing, interactive modals, edition toggles, server fallback/range streaming, and performance/health checks).
3. If writing new tests:
   - Target active deep-sea selectors (e.g., `#conrad-tech-spec-matrix`, `.conrad-spec-tab[data-filter='sensing']`, `#walkalone-inspect-sheet`, `#conrad-diligence-modal`, `#bio-relay-track`).
   - Verify against `http://localhost:8087` before opening a PR.

---

## 7. Commit & PR Standards

- Use standard **Conventional Commits**:
  - `feat(...)`: New user-facing feature or capability
  - `fix(...)`: Bug fix or security patch
  - `perf(...)`: Performance optimization or DOM/WebGL caching
  - `refactor(...)`: Code restructuring without behavior change
  - `test(...)`: Adding or updating test suites
  - `docs(...)`: Documentation or `AGENTS.md` updates
  - `chore(...)`: Maintenance, dependency, or configuration updates
- Keep PRs focused to a single logical change and include test output in the summary.
