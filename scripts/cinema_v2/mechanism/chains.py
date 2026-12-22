"""
Animated Molecular Mechanism Elements:
  - 36 Photorealistic Hexagonal Kaolin Crystal Platelets with 2 Coral '−' Glyphs & Electrostatic Shell each
  - Beat A: Repulsion pulse rings flashing between approaching platelets
  - Beat B (Chitosan): 12 glossy cyan beaded chains carrying '+' glyphs -> dock & cancel 1st '−' site with flash ring!
  - Beat C (PAC): 48 glossy amber ion beads with '+++' markers -> hit remaining '−' site with amber flash ring!
  - Beat D (Anionic PAM): 6 long silky pearl-white bridging chains (animated via Hook empties + bevel_factor_end)
                          uncoiling across the frame, hooking onto the 4 dense clumps & pulling them taut into 1 macro-floc!
  - Beat E (Settling): 36 pale-blue syneresis pore-water droplets streaming upward as the macro-floc plunges!
"""

import math
import random
import bpy
from mathutils import Vector
from .icons import make_hex_platelet_mesh, make_bar_glyph_mesh, make_sphere_mesh, make_ring_mesh, make_beaded_curve
from .solver import (
    FRAME_START,
    FRAME_END,
    BEAT_A_END,
    BEAT_B_START,
    BEAT_B_END,
    BEAT_C_START,
    BEAT_C_END,
    BEAT_D_START,
    BEAT_D_END,
    BEAT_E_START,
    NUM_PLATELETS,
    NUM_MICRO,
    NUM_CLUMPS,
)


def _kf(obj, frame: int, loc=None, rot=None, sca=None, color=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert(data_path="location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if sca is not None:
        obj.scale = sca
        obj.keyframe_insert(data_path="scale", frame=frame)
    if color is not None:
        obj.color = color
        obj.keyframe_insert(data_path="color", frame=frame)


def _flash_ring(name, ring_mesh, pos_fn, f_hit: int, rgb, col, max_sca: float = 2.05, dur: int = 16):
    o = bpy.data.objects.new(name, ring_mesh)
    col.objects.link(o)
    o.location = pos_fn(f_hit)
    _kf(o, FRAME_START, sca=(0.001, 0.001, 0.001), color=(*rgb, 0.0))
    _kf(o, max(FRAME_START, f_hit - 1), loc=pos_fn(f_hit), sca=(0.15, 0.15, 0.15), color=(*rgb, 0.0))
    _kf(o, f_hit + 2, loc=pos_fn(f_hit + 2), sca=(max_sca * 0.55, max_sca * 0.55, max_sca * 0.55), color=(*rgb, 0.92))
    _kf(o, min(FRAME_END, f_hit + dur), loc=pos_fn(min(FRAME_END, f_hit + dur)), sca=(max_sca, max_sca, max_sca), color=(*rgb, 0.0))
    return o


def build_mechanism_elements(sched: dict, mats: dict, col) -> dict:
    rng = random.Random(31415)
    frames = sched["frames"]
    meta = sched["meta"]
    positions = sched["positions"]

    # Reusable mesh prototypes (built once, instanced across all objects!)
    hex_flat = make_hex_platelet_mesh("Proto_HexClay_Flat", radius=0.092, height=0.028, stacked=False)
    hex_stack = make_hex_platelet_mesh("Proto_HexClay_Stacked", radius=0.094, height=0.030, stacked=True)
    minus_mesh = make_bar_glyph_mesh("Proto_Glyph_Minus", "minus", length=0.044, thickness=0.011, depth=0.008, mat=mats["minus_glyph"])
    plus_mesh = make_bar_glyph_mesh("Proto_Glyph_Plus", "plus", length=0.044, thickness=0.011, depth=0.008, mat=mats["plus_glyph"])
    triple_plus_mesh = make_bar_glyph_mesh("Proto_Glyph_TriplePlus", "triple_plus", length=0.038, thickness=0.009, depth=0.007, mat=mats["pac_plus_glyph"])
    shell_mesh = make_sphere_mesh("Proto_ChargeShell", radius=0.128, segs=22, mat=mats["charge_shell"])
    ring_mesh = make_ring_mesh("Proto_PulseRing", major_r=0.092, minor_r=0.0042, mat=mats["ring_flash"])
    chit_bead_mesh = make_sphere_mesh("Proto_ChitosanBead", radius=0.019, segs=16, mat=mats["chitosan_bead"])
    pac_bead_mesh = make_sphere_mesh("Proto_PACIon", radius=0.023, segs=16, mat=mats["pac_ion"])
    pam_bead_mesh = make_sphere_mesh("Proto_PAMBead", radius=0.016, segs=14, mat=mats["pam_bead"])
    drop_mesh = make_sphere_mesh("Proto_PoreWaterDrop", radius=0.015, segs=14, mat=mats["pore_water"])

    def _p_at(idx, f):
        best = min(frames, key=lambda fr: abs(fr - f))
        return positions[best][idx]

    def _mc_at(m_i, f):
        best = min(frames, key=lambda fr: abs(fr - f))
        return sched["micro_centers"][best][m_i]

    # ── 1. 36 Photoreal Hexagonal Kaolin Platelets + Charge Shells + Dual '−' Glyphs ──
    platelet_objs = []
    anchors = {}
    for m in meta:
        idx = m["id"]
        # Assign individual clay mineral PBR material
        mesh_src = hex_stack if m["stacked"] else hex_flat
        p_obj = bpy.data.objects.new(f"HexClay_{idx:02d}", mesh_src.copy())
        p_obj.data.materials.clear()
        p_obj.data.materials.append(mats["clays"][m["mat_idx"]])
        col.objects.link(p_obj)
        s = m["scale"]
        p_obj.scale = (s, s, s)

        r0, r1 = sched["rot_init"][idx], sched["rot_end"][idx]
        for f in frames:
            u = (f - FRAME_START) / float(FRAME_END - FRAME_START)
            rot = (
                r0[0] + (r1[0] - r0[0]) * u,
                r0[1] + (r1[1] - r0[1]) * u,
                r0[2] + (r1[2] - r0[2]) * u,
            )
            _kf(p_obj, f, loc=positions[f][idx], rot=rot)
        platelet_objs.append(p_obj)

        # Named anchor empty (world-following, unrotated so glyphs always face the camera cleanly!)
        anc = bpy.data.objects.new(f"Anchor_Clay_{idx:02d}", None)
        anc.empty_display_size = 0.04
        col.objects.link(anc)
        for f in frames:
            _kf(anc, f, loc=positions[f][idx])
        anchors[idx] = anc

        # Soft Fresnel electrostatic shell: Coral (-2) -> Soft Teal-Slate (-1) -> Transparent (0)
        sh = bpy.data.objects.new(f"Shell_Clay_{idx:02d}", shell_mesh)
        col.objects.link(sh)
        sh.parent = anc
        sh.scale = (s, s, s)
        cf, pf = m["chit_cancel_f"], m["pac_cancel_f"]
        _kf(sh, FRAME_START, color=(1.0, 0.28, 0.18, 0.56))
        _kf(sh, cf - 2, color=(1.0, 0.28, 0.18, 0.58))
        _kf(sh, cf + 8, color=(0.30, 0.68, 0.78, 0.34))
        _kf(sh, pf - 2, color=(0.30, 0.68, 0.78, 0.32))
        _kf(sh, pf + 8, color=(0.95, 0.55, 0.12, 0.0))
        _kf(sh, FRAME_END, color=(0.95, 0.55, 0.12, 0.0))

        # Two crisp coral '−' charge glyphs per platelet (facing -Y camera!)
        for g_side, (gx, gz, f_die, ring_col) in enumerate([
            (-0.072, 0.088, cf, (0.08, 0.88, 1.0)),   # 1st '−' cancelled by Chitosan (cyan flash)
            (0.072, -0.088, pf, (1.0, 0.54, 0.06)),   # 2nd '−' cancelled by PAC (amber flash)
        ]):
            g_obj = bpy.data.objects.new(f"Minus_{idx:02d}_{g_side}", minus_mesh)
            col.objects.link(g_obj)
            g_obj.parent = anc
            g_obj.location = (gx, -0.118, gz)
            _kf(g_obj, FRAME_START, sca=(1.0, 1.0, 1.0))
            _kf(g_obj, f_die - 3, sca=(1.0, 1.0, 1.0))
            _kf(g_obj, f_die, sca=(1.28, 1.28, 1.28))
            _kf(g_obj, f_die + 6, sca=(0.001, 0.001, 0.001))

            # Crisp cancel flash ring at glyph moment on every 3rd platelet (keeps scene super clean!)
            if idx % 2 == 0:
                _flash_ring(
                    f"CancelRing_{idx:02d}_{g_side}",
                    ring_mesh,
                    lambda fr, i=idx, ox=gx, oz=gz: _p_at(i, fr) + Vector((ox, -0.12, oz)),
                    f_die,
                    ring_col,
                    col,
                    max_sca=1.75,
                    dur=15,
                )

    # ── 2. Beat A — Subtle Coral Repulsion Pulse Rings (proves clay repels itself!) ──
    for r_i, (pa, pb, f_rep) in enumerate([(0, 1, 18), (6, 7, 26), (12, 13, 34), (19, 20, 40), (28, 29, 44)]):
        _flash_ring(
            f"RepelRing_{r_i}",
            ring_mesh,
            lambda fr, a=pa, b=pb: 0.5 * (_p_at(a, fr) + _p_at(b, fr)),
            f_rep,
            (1.0, 0.26, 0.18),
            col,
            max_sca=2.25,
            dur=18,
        )

    # ── 3. Beat B — 12 Glossy Cyan Chitosan Chains + '+' Glyphs Docking onto Clay ──
    for m_i in range(NUM_MICRO):
        lead_clay = m_i * 3
        cf = meta[lead_clay]["chit_cancel_f"]
        pts = [(-0.20, 0.0, 0.04), (-0.08, -0.04, -0.05), (0.06, 0.03, 0.05), (0.19, -0.02, -0.03)]
        c_obj, _ = make_beaded_curve(
            f"ChitosanChain_{m_i:02d}", pts, bevel_r=0.011, chain_mat=mats["chitosan_chain"],
            bead_mesh=chit_bead_mesh, bead_count=5, col=col, use_bezier=True
        )
        # Swim in from outer rim -> dock onto micro-floc -> settle softly inside micro-floc!
        start_dir = Vector((math.cos(m_i * 1.1), rng.uniform(-0.35, 0.25), math.sin(m_i * 1.1))).normalized()
        _kf(c_obj, FRAME_START, loc=(0, 0, 0), sca=(0.001, 0.001, 0.001))
        _kf(c_obj, BEAT_B_START - 2, loc=_mc_at(m_i, BEAT_B_START) + start_dir * 0.95, sca=(0.001, 0.001, 0.001))
        _kf(c_obj, BEAT_B_START + 8, loc=_mc_at(m_i, BEAT_B_START + 8) + start_dir * 0.65, sca=(1.0, 1.0, 1.0))
        _kf(c_obj, cf + 4, loc=_mc_at(m_i, min(FRAME_END, cf + 4)), sca=(0.95, 0.95, 0.95))
        _kf(c_obj, BEAT_C_END, loc=_mc_at(m_i, BEAT_C_END), sca=(0.74, 0.74, 0.74))
        _kf(c_obj, BEAT_D_END, loc=_mc_at(m_i, BEAT_D_END), sca=(0.65, 0.65, 0.65))
        _kf(c_obj, FRAME_END, loc=_mc_at(m_i, FRAME_END), sca=(0.60, 0.60, 0.60))

        # Cyan '+' glyph attached to chain that cancels alongside the clay's '−' glyph!
        pg = bpy.data.objects.new(f"ChitosanPlus_{m_i:02d}", plus_mesh)
        col.objects.link(pg)
        pg.parent = c_obj
        pg.location = (0.0, -0.068, 0.072)
        _kf(pg, FRAME_START, sca=(1.0, 1.0, 1.0))
        _kf(pg, cf - 2, sca=(1.0, 1.0, 1.0))
        _kf(pg, cf + 5, sca=(0.001, 0.001, 0.001))

    # ── 4. Beat C — 48 Glossy Amber PAC Ion Clusters with '+++' Glyphs ────────
    for p_i in range(48):
        target_clay = p_i % NUM_PLATELETS
        pf = meta[target_clay]["pac_cancel_f"]
        ion = bpy.data.objects.new(f"PAC_Ion_{p_i:02d}", pac_bead_mesh)
        col.objects.link(ion)
        ang = p_i * 0.85
        entry_off = Vector((1.65 * math.cos(ang), rng.uniform(-0.45, 0.35), 1.35 * math.sin(ang)))
        t_pos = _p_at(target_clay, pf) + Vector((0.05, -0.08, -0.05))
        _kf(ion, FRAME_START, loc=t_pos + entry_off, sca=(0.001, 0.001, 0.001))
        _kf(ion, BEAT_C_START - 2, loc=t_pos + entry_off, sca=(0.001, 0.001, 0.001))
        _kf(ion, BEAT_C_START + 6, loc=t_pos + entry_off * 0.65, sca=(1.0, 1.0, 1.0))
        _kf(ion, pf, loc=t_pos, sca=(1.15, 1.15, 1.15))
        _kf(ion, pf + 12, loc=_p_at(target_clay, min(FRAME_END, pf + 12)), sca=(0.55, 0.55, 0.55))
        _kf(ion, FRAME_END, loc=_p_at(target_clay, FRAME_END), sca=(0.45, 0.45, 0.45))

        # Crisp '+++' micro-glyph on every 3rd PAC ion (instant readability without clutter!)
        if p_i % 3 == 0:
            tp = bpy.data.objects.new(f"PAC_TriplePlus_{p_i:02d}", triple_plus_mesh)
            col.objects.link(tp)
            tp.parent = ion
            tp.location = (0.0, -0.036, 0.044)
            _kf(tp, FRAME_START, sca=(1.0, 1.0, 1.0))
            _kf(tp, pf - 2, sca=(1.0, 1.0, 1.0))
            _kf(tp, pf + 6, sca=(0.001, 0.001, 0.001))

    # ── 5. Beat D — 6 Organic Wavy Silky Pearl-White Anionic PAM Polymer Chains ──
    # Asymmetric organic strand paths with sinusoidal curls + gliding pearl beads (NOT a rigid box+X!)
    pam_specs = [
        (0, 1, Vector((0.08, -0.04, 0.06)), Vector((-0.07, 0.05, -0.05)), 0.22, 1.0),
        (2, 3, Vector((0.06, 0.05, -0.06)), Vector((-0.08, -0.04, 0.05)), -0.20, 1.3),
        (0, 2, Vector((-0.05, 0.04, -0.08)), Vector((0.06, -0.05, 0.07)), 0.18, 2.1),
        (1, 3, Vector((0.07, -0.05, -0.07)), Vector((-0.05, 0.06, 0.08)), -0.19, 2.8),
        (0, 3, Vector((0.09, 0.03, -0.02)), Vector((-0.09, -0.02, 0.03)), 0.24, 3.6),
        (1, 2, Vector((-0.08, -0.04, -0.03)), Vector((0.08, 0.04, 0.02)), -0.23, 4.4),
    ]
    pam_anchors = []
    n_ctrl = 7
    for b_i, (ca, cb, off_a, off_b, amp_z, phase) in enumerate(pam_specs):
        f_grow_start = BEAT_D_START + b_i * 4
        f_hook = f_grow_start + 18
        p_a0 = sched["clump_centers"][BEAT_D_START][ca] + off_a
        p_b0 = sched["clump_centers"][BEAT_D_START][cb] + off_b
        pts = [p_a0.lerp(p_b0, i / float(n_ctrl - 1)) for i in range(n_ctrl)]

        cu_obj, _ = make_beaded_curve(
            f"AnionicPAM_Bridge_{b_i}", pts, bevel_r=0.0095, chain_mat=mats["pam_chain"],
            bead_mesh=None, bead_count=0, col=col, use_bezier=True
        )
        cu = cu_obj.data
        cu.bevel_factor_end = 0.0
        cu.keyframe_insert(data_path="bevel_factor_end", frame=FRAME_START)
        cu.bevel_factor_end = 0.0
        cu.keyframe_insert(data_path="bevel_factor_end", frame=max(FRAME_START, f_grow_start - 1))
        cu.bevel_factor_end = 1.0
        cu.keyframe_insert(data_path="bevel_factor_end", frame=f_hook)
        cu.bevel_factor_end = 1.0
        cu.keyframe_insert(data_path="bevel_factor_end", frame=FRAME_END)

        for pt_i in range(n_ctrl):
            bpy.context.view_layer.objects.active = cu_obj
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.curve.select_all(action="DESELECT")
            cu_obj.data.splines[0].bezier_points[pt_i].select_control_point = True
            bpy.ops.object.hook_add_newob()
            bpy.ops.object.mode_set(mode="OBJECT")

        hooks = [o for o in list(bpy.context.scene.collection.objects) if o.name.startswith("Empty")]
        hooks.sort(key=lambda o: o.name)
        for pt_i, h_obj in enumerate(hooks[:n_ctrl]):
            h_obj.name = f"PAMHook_{b_i}_{pt_i}"
            for ex in list(h_obj.users_collection):
                ex.objects.unlink(h_obj)
            col.objects.link(h_obj)
            t = pt_i / float(n_ctrl - 1)
            for f in frames:
                if f < BEAT_D_START:
                    continue
                pa = sched["clump_centers"][f][ca] + off_a * 0.72
                pb = sched["clump_centers"][f][cb] + off_b * 0.72
                taut_u = min(1.0, max(0.0, (f - f_hook) / 28.0))
                # Organic S-curve sinusoidal drape relaxing gracefully (NOT straight rigid bars!)
                env = math.sin(t * math.pi)
                curl_z = env * (amp_z * math.cos(t * math.pi * 1.6 + phase) * (1.0 - 0.42 * taut_u))
                curl_y = env * (0.14 * math.sin(t * math.pi * 2.0 + phase + f * 0.04) * (1.0 - 0.35 * taut_u))
                curl_x = env * (0.09 * math.sin(t * math.pi * 2.4 + phase))
                pos = pa.lerp(pb, t) + Vector((curl_x, curl_y, curl_z))
                _kf(h_obj, f, loc=pos)

        pam_anchors.append((f"Anchor_Clay_{ca * 9:02d}", f"Anchor_Clay_{cb * 9:02d}"))

        # 3 delicate pearl-white polymer beads along each wavy chain
        for bt in (0.28, 0.50, 0.74):
            b_sp = bpy.data.objects.new(f"PAMBead_{b_i}_{int(bt*100)}", pam_bead_mesh)
            col.objects.link(b_sp)
            _kf(b_sp, FRAME_START, sca=(0.001, 0.001, 0.001))
            _kf(b_sp, f_hook - 6, sca=(0.001, 0.001, 0.001))
            _kf(b_sp, f_hook + 2, sca=(0.88, 0.88, 0.88))
            for f in frames:
                if f >= f_hook - 4:
                    pa = sched["clump_centers"][f][ca] + off_a * 0.72
                    pb = sched["clump_centers"][f][cb] + off_b * 0.72
                    taut_u = min(1.0, max(0.0, (f - f_hook) / 28.0))
                    env = math.sin(bt * math.pi)
                    curl_z = env * (amp_z * math.cos(bt * math.pi * 1.6 + phase) * (1.0 - 0.42 * taut_u))
                    curl_y = env * (0.14 * math.sin(bt * math.pi * 2.0 + phase + f * 0.04) * (1.0 - 0.35 * taut_u))
                    curl_x = env * (0.09 * math.sin(bt * math.pi * 2.4 + phase))
                    _kf(b_sp, f, loc=pa.lerp(pb, bt) + Vector((curl_x, curl_y, curl_z)))

    # ── 6. Beat E — 36 Pale-Blue Pore-Water Droplets (Syneresis) Rising Upward ──
    for d_i in range(36):
        drop = bpy.data.objects.new(f"PoreWaterDrop_{d_i:02d}", drop_mesh)
        col.objects.link(drop)
        f0 = BEAT_E_START - 4 + (d_i % 14)
        base_off = Vector((rng.uniform(-0.34, 0.34), rng.uniform(-0.22, 0.14), rng.uniform(-0.18, 0.12)))
        c0 = 0.25 * sum(sched["clump_centers"][min(frames, key=lambda fr: abs(fr - min(FRAME_END, f0)))], Vector((0, 0, 0))) + base_off
        _kf(drop, FRAME_START, loc=c0, sca=(0.001, 0.001, 0.001))
        _kf(drop, max(FRAME_START, f0 - 1), loc=c0, sca=(0.001, 0.001, 0.001))
        _kf(drop, f0 + 4, loc=c0 + Vector((0, 0, 0.08)), sca=(1.0, 1.0, 1.15))
        _kf(drop, min(FRAME_END, f0 + 30), loc=c0 + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.08, 0.08), 0.72)), sca=(0.45, 0.45, 0.55))

    return {
        "platelets": platelet_objs,
        "anchors": anchors,
        "pam_pairs": pam_anchors,
    }
