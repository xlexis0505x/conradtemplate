"""
Conrad Challenge — 30-Second Deep-Sea Mining Crawler & Rapid Bio-Flocculation Cinema Pipeline
Blender 5.3.0 Procedural Film Production Package (720 frames @ 24 fps = 30.0s)

Updated Formulation (Dec 20, 2026 lab report):
  01. Chitosan (0.5%)             — Bio-based coagulant / flocculant aid: charge neutralisation -> small micro-flocs
  02. PAC (10 mg/mL)              — Inorganic coagulant: aggressive destabilisation -> dense micro-clumps
  03. Anionic PAM (25 mg/mL)      — Polymeric flocculant: long molecular bridging -> large heavy sinking macro-flocs
"""

FPS = 24
FRAME_START = 1
FRAME_END = 720  # 30.0 seconds @ 24 fps

# Crawler world-space travel along -X (Front faces -X, Rear dosing module faces +X)
# Total travel = 15.0 m over 30 s -> 0.50 m/s realistic abyssal nodule collector speed
CRAWLER_X_START = 7.20
CRAWLER_X_END = -7.80

# Exact 30-second multi-shot storytelling timeline (Frames @ 24 fps)
#   Shot 1: f1–132   ( 0.0– 5.5 s) Abyssal Arrival & Curved Crawler Nodule Mining
#   Shot 2: f133–216 ( 5.5– 9.0 s) Unmitigated Plume & Rear Dosing Module Reveal + ADCP Lock
#   Shot 3: f217–348 ( 9.0–14.5 s) Fast Sequential 3-Chemical Release (Chitosan -> PAC -> Anionic PAM)
#   Shot 4: f349–599 (14.5–25.0 s) Slow-Motion Macro Mechanism: How Chitosan + PAC + Anionic PAM Build Large Sinking Flocs
#   Shot 5: f600–720 (25.0–30.0 s) Zoom-Out Finale: Settled Track Bed & Crystal-Clear Ocean
SONAR_LOCK_FRAME = 198       #  8.25 s: Dual ADCP locks wake density & arms dosing bar

CHITOSAN_START = 222         #  9.25 s: 01 Chitosan (0.5% — Ocean Cyan) fires fast across 5 ports
CHITOSAN_END = 262           # 10.92 s

PAC_START = 264              # 11.00 s: 02 PAC (10 mg/mL — Golden Amber-Yellow) fires fast
PAC_END = 304                # 12.67 s

PAM_START = 306              # 12.75 s: 03 Anionic PAM (25 mg/mL — Translucent Aqua-Silver silk) fires fast
PAM_END = 348                # 14.50 s

SLOWMO_START = 349           # 14.54 s: Slow-motion macro showcase of the 3 chemicals working together
SLOWMO_CHITOSAN_END = 425    # 17.71 s: Phase A — Charge neutralisation & small micro-flocs
SLOWMO_PAC_END = 498         # 20.75 s: Phase B — Aggressive PAC destabilisation -> dense micro-clumps
SLOWMO_PAM_END = 599         # 24.96 s: Phase C — Long-chain PAM bridging -> LARGE sinking macro-flocs

ZOOMOUT_START = 600          # 25.00 s .. 30.00 s: Zoom out wide finale (exact user request!)

# Back-compat aliases for modules referencing steady ternary window
STEADY_TERNARY_START = 352


def crawler_x_at_frame(frame: float) -> float:
    """Linear constant-speed crawler travel from CRAWLER_X_START to CRAWLER_X_END."""
    t = max(0.0, min(1.0, (frame - FRAME_START) / float(FRAME_END - FRAME_START)))
    return CRAWLER_X_START + (CRAWLER_X_END - CRAWLER_X_START) * t
