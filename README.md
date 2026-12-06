# Conrad Challenge Prototype (DRUNKEAST / POSEIDON)

Interactive pitch platform for **Energy & Environment**: Deep-Sea Mining Sediment Plume Acoustic Suppression & Ternary Bio-Composite Mitigation.

## Quick Start

```bash
python3 conrad.prototype/server.py 8087
```

- **Global Edition (DRUNKEAST):** `http://localhost:8087/`
- **China Edition (POSEIDON):** `http://localhost:8088/` (`python3 conrad.prototype/server.py 8088` or `/?edition=china` or `/cn/`)
- **Multi-site launcher:** `python3 start.py`

## Structure

- `conrad.prototype/` — Client-side SPA with 4 routes (`/`, `/technology`, `/business`, `/about`), real-time Three.js WebGL 3D engines (`bio-relay-engine.js`, `dispenser-engine.js`, `globe-engine.js`), and dual-edition content (`js/content/`).
- `scripts/` — Automated test runner (`test.sh`), static site builder (`build_site.py`), and Blender 5 asset/render scripts.
- `tests/` — Pytest + Playwright end-to-end test suite (`bash ./scripts/test.sh`).
