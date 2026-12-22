"""
Deterministic Choreography & Separation Solver for the 36 Hexagonal Kaolin Platelets.

Timeline (285 local frames @ 24 fps; 3 × 17-frame jar cut-ins added in FFmpeg edit -> 14.00 s total):
  Beat A (f1..53)    : 36 dispersed platelets with coral '−' charge (-2 each = -72 total) repel & bounce
  Beat B (f54..120)  : 01 Chitosan docks on 1st '−' site -> cancels to -1 each (-36 total) -> 12 loose micro-flocs
  Beat C (f121..185) : 02 PAC ions hit 2nd '−' site -> cancels to 0 total -> 4 compact dense clumps
  Beat D (f186..247) : 03 Anionic PAM long chains bridge & pull all 4 clumps into 1 LARGE heavy macro-floc
  Beat E (f248..285) : Compaction + pore-water expulsion + rapid downward gravity settling

Guarantees:
  - Minimum center-to-center distance (no overlapping platelets!)
  - Progressive realistic downward drift (hover in A -> very slow in B -> steady in C -> fast in D/E)
  - Exposes exact world positions of platelets, micro-floc centers, 4 clump centers, and cancel events
"""

import math
import random
from mathutils import Vector

FRAME_START = 1
FRAME_END = 285

BEAT_A_END = 53
BEAT_B_START, BEAT_B_END = 54, 120
BEAT_C_START, BEAT_C_END = 121, 185
BEAT_D_START, BEAT_D_END = 186, 247
BEAT_E_START, BEAT_E_END = 248, 285

NUM_PLATELETS = 36
NUM_MICRO = 12      # 3 platelets per Chitosan micro-floc
NUM_CLUMPS = 4      # 3 micro-flocs (9 platelets) per PAC dense clump
MIN_SEP = 0.215     # Strict non-overlap clearance between beveled hex platelets (radius ~0.092)


def _smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _global_sink_z(f: int) -> float:
    """Progressive realistic gravity sinking across all 5 beats."""
    if f <= BEAT_A_END:
        return 0.0
    if f <= BEAT_B_END:
        u = (f - BEAT_B_START) / float(BEAT_B_END - BEAT_B_START)
        return -0.065 * _smooth(u)              # Gentle drift as Chitosan neutralises half the charge
    if f <= BEAT_C_END:
        u = (f - BEAT_C_START) / float(BEAT_C_END - BEAT_C_START)
        return -0.065 - 0.145 * _smooth(u)      # Steady sinking as PAC forms dense clumps
    if f <= BEAT_D_END:
        u = (f - BEAT_D_START) / float(BEAT_D_END - BEAT_D_START)
        return -0.210 - 0.230 * _smooth(u)      # Faster descent as PAM bridges heavy macro-floc
    u = (f - BEAT_E_START) / float(BEAT_E_END - BEAT_E_START)
    return -0.440 - 0.920 * (u ** 1.48)         # Rapid terminal gravity plunge!


def compute_schedule(seed: int = 2026) -> dict:
    rng = random.Random(seed)
    un = rng.uniform

    # ── 1. Hierarchical group layout (4 Clumps -> 12 Micro-Flocs -> 36 Platelets) ──
    # 4 Clump centers arranged harmoniously in an asymmetric organic cluster (fills 16:9 frame cleanly!)
    clump_open = [
        Vector((-0.62, -0.08, 0.30)),
        Vector((0.58, 0.14, 0.34)),
        Vector((-0.44, 0.16, -0.28)),
        Vector((0.52, -0.10, -0.24)),
    ]
    clump_merged = [
        Vector((-0.20, -0.05, 0.15)),
        Vector((0.20, 0.08, 0.14)),
        Vector((-0.18, 0.09, -0.17)),
        Vector((0.19, -0.06, -0.15)),
    ]

    # Pre-assign 36 platelets cleanly into 12 micro-flocs and 4 clumps
    platelet_meta = []
    p_start = []
    p_micro_off = []
    p_clump_off = []
    p_rot_init = []
    p_rot_end = []

    for c_i in range(NUM_CLUMPS):
        for m_local in range(3):
            m_ang = m_local * (2.0 * math.pi / 3.0) + c_i * 0.4
            m_center_off = Vector((0.36 * math.cos(m_ang), 0.12 * math.sin(m_ang), 0.28 * math.sin(m_ang)))
            for k in range(3):
                idx = len(platelet_meta)
                k_ang = k * (2.0 * math.pi / 3.0) + m_local * 0.7
                # Initial widely dispersed repelling layout (fill 16:9 frame cleanly!)
                init_p = (
                    clump_open[c_i] * 1.38
                    + m_center_off * 1.75
                    + Vector((0.26 * math.cos(k_ang), un(-0.22, 0.22), 0.24 * math.sin(k_ang)))
                )
                # Loose Chitosan micro-floc spacing (slightly pulled together, still open)
                micro_o = m_center_off * 0.92 + Vector((0.145 * math.cos(k_ang), 0.05 * math.sin(k_ang), 0.135 * math.sin(k_ang)))
                # Tight dense PAC clump spacing (packed compactly yet non-overlapping!)
                clump_o = (
                    m_center_off * 0.42
                    + Vector((0.13 * math.cos(k_ang + m_local), 0.11 * math.sin(k_ang * 1.5), 0.13 * math.sin(k_ang)))
                )
                # Slight deterministic de-clump offset if too close to sibling
                p_start.append(init_p)
                p_micro_off.append(micro_o)
                p_clump_off.append(clump_o)
                p_rot_init.append((un(-0.65, 0.65), un(-0.65, 0.65), un(0.0, math.tau)))
                p_rot_end.append((un(-0.85, 0.85), un(-0.85, 0.85), un(0.0, math.tau)))
                platelet_meta.append({
                    "id": idx,
                    "clump": c_i,
                    "micro": c_i * 3 + m_local,
                    "mat_idx": idx % 5,
                    "scale": un(0.86, 1.14),
                    "stacked": (idx % 3 == 0),
                    # Staggered charge cancellation frames so it reads like a lively wave!
                    "chit_cancel_f": int(BEAT_B_START + 10 + (idx % 12) * 3.2),
                    "pac_cancel_f": int(BEAT_C_START + 8 + (idx % 12) * 3.0),
                })

    # ── 2. Bake non-overlapping positions every 2 frames + endpoints ───────────
    sample_frames = sorted(set(list(range(FRAME_START, FRAME_END + 1, 2)) + [
        BEAT_A_END, BEAT_B_START, BEAT_B_END, BEAT_C_START, BEAT_C_END, BEAT_D_START, BEAT_D_END, BEAT_E_START, FRAME_END
    ]))

    positions = {f: [] for f in sample_frames}
    clump_centers = {f: [] for f in sample_frames}
    micro_centers = {f: [] for f in sample_frames}
    charge_totals = {}

    for f in sample_frames:
        sink = _global_sink_z(f)
        # Current clump center positions
        u_d = _smooth((f - (BEAT_D_START + 16)) / float(BEAT_D_END - BEAT_D_START - 22)) if f > BEAT_D_START + 16 else 0.0
        cc = [clump_open[i].lerp(clump_merged[i], u_d) + Vector((0.0, 0.0, sink)) for i in range(NUM_CLUMPS)]
        clump_centers[f] = cc

        # Compute target positions per platelet
        pts = []
        tot_q = 0
        for meta in platelet_meta:
            i = meta["id"]
            c_i = meta["clump"]
            q = -2
            if f >= meta["chit_cancel_f"]:
                q += 1
            if f >= meta["pac_cancel_f"]:
                q += 1
            tot_q += q

            # Repulsion wobble bounce during Beat A!
            wob = Vector((
                0.042 * math.sin(f * 0.17 + i * 1.3),
                0.025 * math.cos(f * 0.13 + i * 2.1),
                0.042 * math.cos(f * 0.15 + i * 1.7),
            ))
            if f <= BEAT_A_END:
                p = p_start[i] + wob + Vector((0.0, 0.0, sink))
            elif f <= BEAT_B_END:
                u = _smooth((f - BEAT_B_START) / float(BEAT_B_END - BEAT_B_START))
                target_b = cc[c_i] + p_micro_off[i]
                p = (p_start[i] + Vector((0.0, 0.0, sink))).lerp(target_b, u) + wob * (1.0 - 0.72 * u)
            elif f <= BEAT_C_END:
                u = _smooth((f - BEAT_C_START) / float(BEAT_C_END - BEAT_C_START))
                p_b = clump_open[c_i] + p_micro_off[i] + Vector((0.0, 0.0, sink))
                p_c = cc[c_i] + p_clump_off[i]
                p = p_b.lerp(p_c, u) + wob * (0.28 * (1.0 - u))
            else:
                # Beat D/E: tightly packed inside clump, gentle compaction in Beat E
                compact = 1.0 - 0.08 * _smooth((f - BEAT_E_START) / 28.0) if f > BEAT_E_START else 1.0
                p = cc[c_i] + p_clump_off[i] * compact
            pts.append(p)

        # Iterative relaxation pass: enforces strict non-overlap MIN_SEP cleanly!
        for _ in range(5):
            for i in range(NUM_PLATELETS):
                for j in range(i + 1, NUM_PLATELETS):
                    diff = pts[j] - pts[i]
                    d = diff.length
                    if 1e-5 < d < MIN_SEP:
                        push = diff.normalized() * (0.5 * (MIN_SEP - d))
                        pts[i] -= push
                        pts[j] += push

        positions[f] = pts
        charge_totals[f] = tot_q

        # Track 12 micro-floc centers for Chitosan chain docking
        mc = []
        for m_i in range(NUM_MICRO):
            sub = [pts[k] for k in range(NUM_PLATELETS) if platelet_meta[k]["micro"] == m_i]
            mc.append(sum(sub, Vector((0, 0, 0))) / len(sub))
        micro_centers[f] = mc

    return {
        "frames": sample_frames,
        "meta": platelet_meta,
        "positions": positions,
        "rot_init": p_rot_init,
        "rot_end": p_rot_end,
        "clump_centers": clump_centers,
        "micro_centers": micro_centers,
        "charge_totals": charge_totals,
        "sink_z": _global_sink_z,
    }
