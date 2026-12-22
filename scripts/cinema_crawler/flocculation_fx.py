"""
Movie-Grade Hybrid Plume, Sequential Chitosan/PAC/Anionic-PAM Jets & Slow-Motion Flocculation FX.

Updated Chemistry Sequence (Dec 20, 2026 lab report):
  01. Chitosan (0.5%, Ocean Cyan)          — Charge neutralisation -> small initial micro-flocs
  02. PAC (10 mg/mL, Golden Amber-Yellow)  — Aggressive destabilisation -> dense micro-clumps
  03. Anionic PAM (25 mg/mL, Aqua-Emerald) — Long molecular bridging -> LARGE heavy sinking macro-flocs

Includes BOTH:
  - 13,500-particle Lagrangian wake simulation transitioning from clay -> Chitosan -> PAC -> PAM -> settled bed
  - Dedicated Hero Slow-Motion Cooperative Showcase (visible right in front of Cam04 during f349..599, 14.5–25.0s)
    explicitly showing 3 small Chitosan micro-flocs tightened by PAC and lassoed together by long glowing
    Anionic PAM polymer bridges into one massive heavy macro-floc that plunges straight to the seabed!
"""

import math
import random
import bpy
from . import (
    FRAME_START,
    FRAME_END,
    CRAWLER_X_START,
    CRAWLER_X_END,
    CHITOSAN_START,
    CHITOSAN_END,
    PAC_START,
    PAC_END,
    PAM_START,
    PAM_END,
    SLOWMO_START,
    SLOWMO_CHITOSAN_END,
    SLOWMO_PAC_END,
    SLOWMO_PAM_END,
    ZOOMOUT_START,
    STEADY_TERNARY_START,
    crawler_x_at_frame,
)
from .utils import (
    get_or_create_collection,
    move_to_collection,
    smooth_shade,
    box,
    tube_path,
    join_meshes,
    kf,
    set_interpolation,
    add_fcurve_noise,
    gn_math,
    gn_sep_xyz,
    gn_comb_xyz,
    gn_map_range,
)


def _create_organic_silt_clump(name, rx, ry, rz, seed, mat):
    random.seed(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    p1 = random.uniform(2.8, 4.8)
    p2 = random.uniform(3.0, 5.2)
    for v in obj.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        crag = 1.0 + 0.28 * math.sin(x * p1 + seed) * math.cos(y * p2) + 0.18 * math.cos(z * 4.5 - x * 3.1)
        v.co.x = x * rx * crag
        v.co.y = y * ry * crag
        v.co.z = z * rz * crag
    obj.data.update()
    smooth_shade(obj)
    obj.data.materials.append(mat)
    return obj


def _build_10_floc_stage_prototypes(proto_root_col, mats) -> bpy.types.Collection:
    """
    10 alphabetically ordered prototypes matching the new Chitosan -> PAC -> Anionic PAM science:
      0..2: Raw dispersed pelagic/kaolin clay silt grains
      3..4: 01 Chitosan small micro-flocs (clay + ocean-cyan charge-neutralising filaments)
      5..6: 02 PAC dense micro-clumps (tight clay aggregates + golden-amber coagulant halo)
      7..9: 03 Anionic PAM large heavy macro-flocs (multi-clump bridged aggregates + long aqua-emerald chains)
    """
    floc_col = get_or_create_collection("99b_FlocStage_Protos", parent=proto_root_col, hide_render=True)

    # ── Indices 0, 1, 2: Raw Dispersed Clay Silt Grains ──────────────────────
    for idx, (rx, ry, rz) in enumerate(((0.015, 0.011, 0.007), (0.013, 0.012, 0.008), (0.017, 0.010, 0.006))):
        p = _create_organic_silt_clump(f"Proto_0{idx}_RawClay", rx, ry, rz, 100 + idx * 17, mats["clay_platelet"])
        move_to_collection(p, floc_col)

    # ── Indices 3, 4: Chitosan-Bound Small Micro-Flocs (Cyan) ────────────────
    for idx in (3, 4):
        random.seed(300 + idx * 29)
        parts = []
        for k in range(3):
            ang = k * (2.0 * math.pi / 3.0) + random.uniform(-0.25, 0.25)
            pl = _create_organic_silt_clump(
                f"Tmp_C1_Clay_{idx}_{k}", 0.013, 0.010, 0.008, 310 + idx * 10 + k, mats["clay_platelet"]
            )
            pl.location = (0.014 * math.cos(ang), 0.014 * math.sin(ang), random.uniform(-0.007, 0.007))
            parts.append(pl)
        strand_pts = [
            (-0.022, -0.010, -0.007),
            (-0.004, 0.016, 0.009),
            (0.014, -0.012, 0.006),
            (0.021, 0.011, -0.006),
        ]
        parts.append(tube_path(f"Tmp_C1_Cyan_{idx}", strand_pts, 0.0036, mats["chitosan_strand"], res=5))
        join_meshes(f"Proto_0{idx}_ChitosanMicroFloc", parts, col=floc_col)

    # ── Indices 5, 6: PAC Destabilised Dense Micro-Clumps (Golden Amber) ─────
    for idx in (5, 6):
        random.seed(500 + idx * 37)
        parts = []
        for k in range(5):
            lobe = _create_organic_silt_clump(
                f"Tmp_C2_Lobe_{idx}_{k}", 0.016, 0.013, 0.010, 520 + idx * 10 + k, mats["clay_platelet"]
            )
            lobe.location = (
                random.uniform(-0.013, 0.013),
                random.uniform(-0.013, 0.013),
                random.uniform(-0.009, 0.009),
            )
            parts.append(lobe)
        parts.append(
            tube_path(
                f"Tmp_C2_Amber_{idx}",
                [(-0.022, -0.012, -0.006), (0.0, 0.018, 0.010), (0.022, -0.008, -0.006)],
                0.0048,
                mats["pac_coat"],
                res=5,
            )
        )
        parts.append(
            tube_path(
                f"Tmp_C2_Cyan_{idx}",
                [(-0.018, 0.012, 0.008), (0.004, -0.014, -0.005), (0.020, 0.008, 0.007)],
                0.0028,
                mats["chitosan_strand"],
                res=5,
            )
        )
        join_meshes(f"Proto_0{idx}_PACMicroClump", parts, col=floc_col)

    # ── Indices 7, 8, 9: Anionic PAM Bridged LARGE Heavy Macro-Flocs ─────────
    for idx in (7, 8, 9):
        random.seed(700 + idx * 41)
        parts = []
        # 2 distinct tightly-clumped cores pulled together by long glowing aqua-emerald PAM bridges!
        for c_sgn in (-1.0, 1.0):
            cx_o = c_sgn * 0.022
            for k in range(4):
                core = _create_organic_silt_clump(
                    f"Tmp_C3_Core_{idx}_{c_sgn}_{k}",
                    0.017,
                    0.014,
                    0.011,
                    730 + idx * 17 + k + (0 if c_sgn < 0 else 50),
                    mats["clay_platelet"],
                )
                core.location = (
                    cx_o + random.uniform(-0.010, 0.010),
                    random.uniform(-0.012, 0.012),
                    random.uniform(-0.008, 0.008),
                )
                parts.append(core)
            parts.append(
                tube_path(
                    f"Tmp_C3_PACAccent_{idx}_{c_sgn}",
                    [(cx_o - 0.014, 0.0, 0.006), (cx_o, 0.014, -0.006), (cx_o + 0.014, -0.008, 0.005)],
                    0.0032,
                    mats["pac_coat"],
                    res=5,
                )
            )
        # Signature long Anionic PAM polymeric molecular bridge strands linking both clumps!
        for b_sgn in (-1.0, 1.0):
            bridge_pts = [
                (-0.036, b_sgn * 0.014, -0.008),
                (-0.012, -b_sgn * 0.018, 0.016),
                (0.012, b_sgn * 0.018, 0.014),
                (0.036, -b_sgn * 0.012, -0.007),
            ]
            parts.append(tube_path(f"Tmp_C3_PAMBridge_{idx}_{b_sgn}", bridge_pts, 0.0044, mats["pam_bridge"], res=6))
        join_meshes(f"Proto_0{idx}_PAMMacroFloc", parts, col=floc_col)

    return floc_col


def _build_volumetric_plume_clouds(fx_col, crawler_root, mats):
    front_plume = box(
        "VolPlume_FrontCollector", (1.55, 2.90, 0.96), (-2.42, 0.0, 0.42),
        mats["vol_raw_plume"], bev=0.0, col=fx_col, parent=crawler_root
    )
    front_plume.display_type = "WIRE"

    for sy in (-1, 1):
        tp = box(
            f"VolPlume_TrackChurn_{sy}", (2.10, 0.94, 0.88), (0.95, sy * 1.12, 0.40),
            mats["vol_raw_plume"], bev=0.0, col=fx_col, parent=crawler_root
        )
        tp.display_type = "WIRE"

    x_dosing_world = crawler_x_at_frame(CHITOSAN_START) + 2.35
    unmit_center_x = (CRAWLER_X_START + 2.4 + x_dosing_world) * 0.5
    unmit_cloud = box(
        "VolPlume_UnmitigatedToweringTrail", (1.0, 1.0, 1.0), (CRAWLER_X_START + 2.2, 0.0, 1.10),
        mats["vol_raw_plume"], bev=0.0, col=fx_col
    )
    unmit_cloud.display_type = "WIRE"
    kf(unmit_cloud, 1, loc=(CRAWLER_X_START + 2.3, 0.0, 0.82), sca=(1.8, 2.6, 1.4))
    kf(unmit_cloud, CHITOSAN_START, loc=(unmit_center_x, 0.05, 1.48), sca=(7.2, 4.5, 2.9))
    kf(unmit_cloud, FRAME_END, loc=(unmit_center_x + 0.65, 0.25, 1.95), sca=(8.8, 5.8, 3.5))
    set_interpolation(unmit_cloud)

    rear_wake = box(
        "VolPlume_ActiveRearWake", (1.0, 1.0, 1.0), (4.10, 0.0, 1.40),
        mats["vol_raw_plume"], bev=0.0, col=fx_col, parent=crawler_root
    )
    rear_wake.display_type = "WIRE"
    kf(rear_wake, 1, loc=(4.25, 0.0, 1.45), sca=(4.8, 4.1, 2.85))
    kf(rear_wake, CHITOSAN_START, loc=(4.35, 0.0, 1.48), sca=(5.2, 4.3, 3.00))
    kf(rear_wake, CHITOSAN_END, loc=(3.75, 0.0, 1.08), sca=(4.0, 3.4, 2.05))
    kf(rear_wake, PAC_END, loc=(3.30, 0.0, 0.72), sca=(3.0, 2.85, 1.32))
    kf(rear_wake, PAM_END, loc=(2.95, 0.0, 0.44), sca=(2.2, 2.50, 0.78))
    kf(rear_wake, ZOOMOUT_START, loc=(2.68, 0.0, 0.22), sca=(1.55, 2.25, 0.42))
    kf(rear_wake, FRAME_END, loc=(2.65, 0.0, 0.21), sca=(1.50, 2.20, 0.40))
    set_interpolation(rear_wake)


def _build_sequential_chemical_jets(fx_col, crawler_root, nozzle_coords, mats):
    """
    Fast sequential 5-port diffuser release:
      01. Chitosan (Ocean Cyan)          f222 -> f262
      02. PAC (Golden Amber-Yellow)      f264 -> f304
      03. Anionic PAM (Aqua-Emerald)     f306 -> f348
    """
    jet_specs = [
        (
            "01_Chitosan", mats["vol_jet_chitosan"], mats["chitosan_strand"],
            [(222, 262), (358, 390), (464, 496), (570, 602), (676, 708)],
            0.0, (0.04, 0.88, 1.0),
        ),
        (
            "02_PAC", mats["vol_jet_pac"], mats["pac_coat"],
            [(264, 304), (392, 424), (498, 530), (604, 636)],
            0.015, (1.0, 0.68, 0.08),
        ),
        (
            "03_AnionicPAM", mats["vol_jet_pam"], mats["pam_bridge"],
            [(306, 348), (426, 458), (532, 564), (638, 670)],
            -0.015, (0.28, 0.96, 0.74),
        ),
    ]

    pitch = math.radians(-34.0)
    for label, vol_mat, strand_mat, windows, y_jit, l_col in jet_specs:
        grp = bpy.data.objects.new(f"ChemJetGroup_{label}", None)
        fx_col.objects.link(grp)
        grp.parent = crawler_root

        for p_idx, (nx, ny, nz) in enumerate(nozzle_coords):
            jet_len = 0.86
            bpy.ops.mesh.primitive_cone_add(
                vertices=20, radius1=0.25, radius2=0.032, depth=jet_len, location=(0.0, 0.0, -jet_len * 0.5)
            )
            jc = bpy.context.active_object
            jc.name = f"VolJet_{label}_Port{p_idx}"
            bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
            jc.location = (nx, ny + y_jit, nz)
            jc.rotation_euler = (0.0, pitch, 0.0)
            jc.display_type = "WIRE"
            jc.data.materials.append(vol_mat)
            move_to_collection(jc, fx_col)
            jc.parent = grp

            for s_idx in range(6):
                random.seed(1200 + p_idx * 37 + s_idx * 13 + windows[0][0])
                t_d = (s_idx + 0.6) / 6.2
                sp_y = random.uniform(-0.085, 0.085) * (0.4 + t_d)
                gx = nx + (0.10 + 0.54 * t_d)
                gy = ny + y_jit + sp_y
                gz = nz - (0.04 + 0.24 * t_d) + random.uniform(-0.02, 0.02)
                glob = _create_organic_silt_clump(
                    f"JetMistGlob_{label}_P{p_idx}_{s_idx}",
                    0.024 * (0.7 + 0.6 * t_d),
                    0.019 * (0.7 + 0.6 * t_d),
                    0.015 * (0.7 + 0.6 * t_d),
                    1500 + p_idx * 19 + s_idx,
                    strand_mat,
                )
                glob.location = (gx, gy, gz)
                move_to_collection(glob, fx_col)
                glob.parent = grp
                kf(glob, FRAME_START, rot=(0.0, 0.0, 0.0))
                kf(glob, FRAME_END, rot=(0.0, 0.0, 0.0))
                add_fcurve_noise(glob, "rotation_euler", strengths=(0.35, 0.28, 0.40), scale=3.5, seed=p_idx * 10 + s_idx)

        jl_data = bpy.data.lights.new(f"ChemBurstLight_{label}", type="POINT")
        jl_data.shadow_soft_size = 0.72
        jl_data.color = l_col
        jl_obj = bpy.data.objects.new(f"ChemBurstLight_{label}", jl_data)
        fx_col.objects.link(jl_obj)
        jl_obj.parent = crawler_root
        jl_obj.location = (2.62, 0.0, 0.58)
        peak_e = 240.0

        # Cyclic 1 -> 2 -> 3 pulsing across Shot 3, 15-19s zoom-in, AND finale!
        jl_data.energy = 0.0
        jl_data.keyframe_insert(data_path="energy", frame=FRAME_START)
        kf(grp, FRAME_START, sca=(0.001, 0.001, 0.001))
        for f_on, f_off in windows:
            for fk, ev, sc in (
                (f_on - 2, 0.0, (0.001, 0.001, 0.001)),
                (f_on + 4, peak_e, (1.06, 1.04, 1.10)),
                (f_off - 4, peak_e, (1.00, 1.00, 1.00)),
                (f_off + 3, 0.0, (0.001, 0.001, 0.001)),
            ):
                jl_data.energy = ev
                jl_data.keyframe_insert(data_path="energy", frame=fk)
                kf(grp, fk, sca=sc)
        jl_data.energy = 0.0
        jl_data.keyframe_insert(data_path="energy", frame=FRAME_END)
        kf(grp, FRAME_END, sca=(0.001, 0.001, 0.001))
        set_interpolation(grp)


def _build_slowmo_cooperative_hero_cluster(fx_col, mats):
    """
    HERO SLOW-MOTION MECHANISM SHOWCASE (Shot 4: f349–599 | 14.5–25.0 s) — IN WORLD SPACE!
    Anchored at the exact world X where the crawler's 5-port diffuser passes at f349:
      As the crawler continues moving forward (-X), it drives cleanly OUT of the left side of the
      camera frame while the camera stays locked on the sinking Chitosan -> PAC -> Anionic PAM flocs!
    """
    world_x = crawler_x_at_frame(SLOWMO_START) + 2.75
    root = bpy.data.objects.new("HeroSlowMo_CooperativeFlocCluster", None)
    fx_col.objects.link(root)
    # WORLD SPACE (NO crawler_root parent!) — progressively sinks AS each chemical works!
    root.location = (world_x, 0.0, 0.88)

    kf(root, FRAME_START, loc=(world_x, 0.0, 0.88), sca=(0.001, 0.001, 0.001))
    kf(root, SLOWMO_START - 2, loc=(world_x, 0.0, 0.88), sca=(0.001, 0.001, 0.001))
    kf(root, SLOWMO_START + 8, loc=(world_x, 0.0, 0.88), sca=(1.0, 1.0, 1.0))
    kf(root, SLOWMO_CHITOSAN_END, loc=(world_x + 0.04, 0.0, 0.70), sca=(1.0, 1.0, 1.0))   # Slowly sinks during Chitosan!
    kf(root, SLOWMO_PAC_END, loc=(world_x + 0.08, 0.0, 0.48), sca=(1.0, 1.0, 1.0))        # Sinks faster during PAC!
    kf(root, 550, loc=(world_x + 0.12, 0.0, 0.28), sca=(1.0, 1.0, 1.0))                   # Heavy PAM macro-floc forms & descends!
    kf(root, 594, loc=(world_x + 0.14, 0.0, 0.10), sca=(1.08, 1.08, 0.80))                # Smooth landing onto seabed rut!
    kf(root, FRAME_END, loc=(world_x + 0.14, 0.0, 0.09), sca=(1.08, 1.08, 0.76))
    set_interpolation(root)

    # Dedicated soft underwater showcase light following the sinking macro-floc after the crawler leaves!
    sl_d = bpy.data.lights.new("SlowMo_WorldKeyLight", type="POINT")
    sl_d.shadow_soft_size = 0.65
    sl_d.color = (0.72, 0.90, 1.0)
    sl_o = bpy.data.objects.new("SlowMo_WorldKeyLight", sl_d)
    fx_col.objects.link(sl_o)
    sl_o.parent = root
    sl_o.location = (1.15, -1.25, 0.85)
    for fk, ev in ((1, 0.0), (SLOWMO_START - 4, 0.0), (SLOWMO_START + 8, 220.0), (620, 200.0), (FRAME_END, 90.0)):
        sl_d.energy = ev
        sl_d.keyframe_insert(data_path="energy", frame=fk)

    # 3 Distinct Sub-Clump Centers that stay separate under Chitosan & PAC, then PULL TOGETHER under Anionic PAM!
    sub_centers_open = [
        (0.0, -0.34, 0.14),
        (0.08, 0.02, -0.10),
        (-0.06, 0.34, 0.12),
    ]
    sub_centers_merged = [
        (0.0, -0.095, 0.045),
        (0.025, 0.005, -0.035),
        (-0.02, 0.095, 0.035),
    ]

    for g_idx, (open_c, merged_c) in enumerate(zip(sub_centers_open, sub_centers_merged)):
        grp = bpy.data.objects.new(f"SlowMo_SubClump_{g_idx}", None)
        fx_col.objects.link(grp)
        grp.parent = root
        kf(grp, SLOWMO_START, loc=open_c)
        kf(grp, SLOWMO_CHITOSAN_END, loc=(open_c[0] * 0.92, open_c[1] * 0.90, open_c[2] * 0.92))
        kf(grp, SLOWMO_PAC_END, loc=(open_c[0] * 0.86, open_c[1] * 0.82, open_c[2] * 0.86))
        kf(grp, 552, loc=merged_c)   # PULLED TOGETHER by Anionic PAM bridges!
        kf(grp, FRAME_END, loc=merged_c)
        set_interpolation(grp)

        # 8 Clay grains per sub-clump: dispersed -> pulled into loose micro-floc (Chitosan) -> tight dense clump (PAC)!
        random.seed(2100 + g_idx * 91)
        for p_i in range(8):
            grain = _create_organic_silt_clump(
                f"SlowMo_Clay_{g_idx}_{p_i}",
                random.uniform(0.028, 0.042),
                random.uniform(0.024, 0.036),
                random.uniform(0.018, 0.028),
                2200 + g_idx * 31 + p_i,
                mats["clay_platelet"],
            )
            move_to_collection(grain, fx_col)
            grain.parent = grp

            ang = p_i * (2.0 * math.pi / 8.0) + random.uniform(-0.3, 0.3)
            elev = random.uniform(-0.10, 0.10)
            p_open = (0.14 * math.cos(ang), 0.14 * math.sin(ang), elev)
            p_chit = (0.095 * math.cos(ang), 0.095 * math.sin(ang), elev * 0.72)  # small micro-floc
            p_pac = (0.052 * math.cos(ang), 0.052 * math.sin(ang), elev * 0.45)   # tight aggressive PAC clump!

            kf(grain, SLOWMO_START, loc=p_open, rot=(0.0, 0.0, 0.0))
            kf(grain, SLOWMO_CHITOSAN_END, loc=p_chit, rot=(0.6, 0.4, 0.8))
            kf(grain, SLOWMO_PAC_END, loc=p_pac, rot=(1.2, 0.9, 1.5))
            kf(grain, 560, loc=(p_pac[0] * 0.86, p_pac[1] * 0.86, p_pac[2] * 0.86), rot=(1.5, 1.1, 1.8))
            set_interpolation(grain)

        # Phase A Visual: Glowing Ocean-Cyan Chitosan Charge-Neutralising Coil
        chit_pts = [
            (-0.08, -0.07, -0.04),
            (-0.02, 0.09, 0.06),
            (0.08, -0.06, 0.05),
            (0.07, 0.08, -0.05),
        ]
        chit_coil = tube_path(f"SlowMo_ChitosanCoil_{g_idx}", chit_pts, 0.0085, mats["chitosan_strand"], res=6, col=fx_col, parent=grp)
        kf(chit_coil, SLOWMO_START, sca=(0.001, 0.001, 0.001))
        kf(chit_coil, SLOWMO_START + 22, sca=(1.05, 1.05, 1.05))
        kf(chit_coil, SLOWMO_CHITOSAN_END, sca=(0.95, 0.95, 0.95))
        kf(chit_coil, SLOWMO_PAC_END, sca=(0.76, 0.76, 0.76))
        set_interpolation(chit_coil)

        # Phase B Visual: Glowing Golden-Amber PAC Aggressive Coagulation Shell Rings
        pac_pts = [
            (-0.09, 0.02, -0.06),
            (0.0, 0.08, 0.06),
            (0.09, -0.03, 0.05),
            (0.01, -0.08, -0.05),
            (-0.09, 0.02, -0.06),
        ]
        pac_ring = tube_path(f"SlowMo_PACRing_{g_idx}", pac_pts, 0.0105, mats["pac_coat"], res=6, col=fx_col, parent=grp)
        kf(pac_ring, SLOWMO_START, sca=(0.001, 0.001, 0.001))
        kf(pac_ring, SLOWMO_CHITOSAN_END - 4, sca=(0.001, 0.001, 0.001))
        kf(pac_ring, SLOWMO_CHITOSAN_END + 22, sca=(1.12, 1.12, 1.12))
        kf(pac_ring, SLOWMO_PAC_END, sca=(0.78, 0.78, 0.78))  # Snaps tight around the dense micro-clump!
        set_interpolation(pac_ring)

    # Phase C Visual: Long Glowing Aqua-Emerald Anionic PAM Molecular Bridge Ribbons
    # Physically shoot out between all 3 micro-clumps & contract them into ONE huge macro-floc!
    bridge_pairs = [
        ((0.0, -0.34, 0.14), (0.08, 0.02, -0.10)),
        ((0.08, 0.02, -0.10), (-0.06, 0.34, 0.12)),
        ((-0.06, 0.34, 0.12), (0.0, -0.34, 0.14)),
    ]
    for b_idx, (p_a, p_b) in enumerate(bridge_pairs):
        mid = (0.5 * (p_a[0] + p_b[0]) + 0.04, 0.5 * (p_a[1] + p_b[1]), 0.5 * (p_a[2] + p_b[2]) + 0.06)
        pam_pts = [p_a, mid, p_b]
        pam_ribbon = tube_path(
            f"SlowMo_AnionicPAM_Bridge_{b_idx}", pam_pts, 0.0115, mats["pam_bridge"], res=8, col=fx_col, parent=root
        )
        kf(pam_ribbon, SLOWMO_START, sca=(0.001, 0.001, 0.001))
        kf(pam_ribbon, SLOWMO_PAC_END - 4, sca=(0.001, 0.001, 0.001))
        kf(pam_ribbon, SLOWMO_PAC_END + 18, sca=(1.02, 1.02, 1.02))   # Shoots out & spans full gap!
        kf(pam_ribbon, 552, sca=(0.34, 0.34, 0.34))                   # Pulls all 3 clumps tight into ONE giant floc!
        set_interpolation(pam_ribbon)


def _build_lagrangian_flocculation_gn(fx_col, floc_proto_col):
    """
    13,500-particle Closed-Form Lagrangian Wake Simulation with constant point topology
    (scaled to 0 before birth so zero motion-blur/index-swap streaks ever occur).
    """
    sim_mesh = bpy.data.meshes.new("WakeFlocculation_Carrier")
    sim_obj = bpy.data.objects.new("Abyssal_Flocculation_ParticleSystem", sim_mesh)
    fx_col.objects.link(sim_obj)

    ng = bpy.data.node_groups.new("GN_LagrangianFlocculation", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_out = ng.nodes.new("NodeGroupOutput")
    n_out.location = (2600, 0)

    pts = ng.nodes.new("GeometryNodePoints")
    pts.inputs["Count"].default_value = 1600
    pts.location = (-2200, 200)

    time_n = ng.nodes.new("GeometryNodeInputSceneTime")
    time_n.location = (-2200, -120)
    frame = time_n.outputs["Frame"]

    rnd_birth = ng.nodes.new("FunctionNodeRandomValue")
    rnd_birth.data_type = "FLOAT"
    rnd_birth.inputs["Min"].default_value = -35.0
    rnd_birth.inputs["Max"].default_value = float(FRAME_END)
    rnd_birth.inputs["Seed"].default_value = 101
    rnd_birth.location = (-2200, -340)
    birth_f = rnd_birth.outputs["Value"]

    age_f = gn_math(ng, "SUBTRACT", frame, birth_f, loc=(-1940, -220))
    born_mask = gn_math(ng, "GREATER_THAN", age_f, 0.0, loc=(-1740, 120))
    tau = gn_math(ng, "DIVIDE", gn_math(ng, "MAXIMUM", age_f, 0.0, loc=(-1740, -220)), 24.0, loc=(-1560, -220))

    v_pf = (CRAWLER_X_END - CRAWLER_X_START) / float(FRAME_END - FRAME_START)
    bf_rel = gn_math(ng, "SUBTRACT", birth_f, 1.0, loc=(-1940, -480))
    cx_birth = gn_math(
        ng, "ADD", CRAWLER_X_START, gn_math(ng, "MULTIPLY", bf_rel, v_pf, loc=(-1740, -480)), loc=(-1560, -480)
    )

    rnd_spawn = ng.nodes.new("FunctionNodeRandomValue")
    rnd_spawn.data_type = "FLOAT_VECTOR"
    rnd_spawn.inputs["Min"].default_value = (1.75, -1.14, 0.10)
    rnd_spawn.inputs["Max"].default_value = (2.46, 1.14, 0.44)
    rnd_spawn.inputs["Seed"].default_value = 202
    rnd_spawn.location = (-1740, -700)
    dx0, y0, z0 = gn_sep_xyz(ng, rnd_spawn.outputs["Value"], loc=(-1520, -700))
    x0 = gn_math(ng, "ADD", cx_birth, dx0, loc=(-1300, -560))

    treatable = gn_map_range(ng, birth_f, float(CHITOSAN_START - 28), float(CHITOSAN_START - 2), 0.0, 1.0, loc=(-1300, -220))

    c1_time = gn_map_range(ng, frame, float(CHITOSAN_START), float(CHITOSAN_START + 16), 0.0, 1.0, loc=(-1300, 40))
    c1_tau = gn_map_range(ng, tau, 0.02, 0.24, 0.0, 1.0, loc=(-1300, -80))
    c1 = gn_math(ng, "MULTIPLY", treatable, gn_math(ng, "MULTIPLY", c1_time, c1_tau, loc=(-1080, -20)), loc=(-900, -40))

    c2_time = gn_map_range(ng, frame, float(PAC_START), float(PAC_START + 18), 0.0, 1.0, loc=(-1300, 280))
    c2_tau = gn_map_range(ng, tau, 0.12, 0.42, 0.0, 1.0, loc=(-1300, 160))
    c2 = gn_math(ng, "MULTIPLY", treatable, gn_math(ng, "MULTIPLY", c2_time, c2_tau, loc=(-1080, 220)), loc=(-900, 200))

    c3_time = gn_map_range(ng, frame, float(PAM_START), float(PAM_START + 18), 0.0, 1.0, loc=(-1300, 520))
    c3_tau = gn_map_range(ng, tau, 0.22, 0.58, 0.0, 1.0, loc=(-1300, 400))
    c3 = gn_math(ng, "MULTIPLY", treatable, gn_math(ng, "MULTIPLY", c3_time, c3_tau, loc=(-1080, 460)), loc=(-900, 440))

    contain_raw = gn_math(
        ng, "ADD", gn_math(ng, "MULTIPLY", c1, 0.42, loc=(-680, 20)), gn_math(ng, "MULTIPLY", c2, 0.52, loc=(-680, 160)),
        loc=(-500, 90),
    )
    contain = gn_math(ng, "MINIMUM", contain_raw, 0.94, loc=(-330, 90))
    turb_keep = gn_math(ng, "SUBTRACT", 1.0, contain, loc=(-160, 90))

    tau_shift = gn_comb_xyz(
        ng,
        gn_math(ng, "ADD", x0, gn_math(ng, "MULTIPLY", tau, 0.35, loc=(-1080, -820)), loc=(-900, -820)),
        y0,
        gn_math(ng, "ADD", z0, gn_math(ng, "MULTIPLY", tau, 0.25, loc=(-1080, -940)), loc=(-900, -940)),
        loc=(-700, -880),
    )
    turb_noise = ng.nodes.new("ShaderNodeTexNoise")
    turb_noise.inputs["Scale"].default_value = 0.85
    turb_noise.inputs["Detail"].default_value = 4.0
    turb_noise.location = (-500, -880)
    ng.links.new(tau_shift, turb_noise.inputs["Vector"])

    nx_r, ny_r, nz_r = gn_sep_xyz(ng, turb_noise.outputs["Color"], loc=(-300, -880))
    nx = gn_math(ng, "SUBTRACT", nx_r, 0.5, loc=(-120, -800))
    ny = gn_math(ng, "SUBTRACT", ny_r, 0.5, loc=(-120, -900))
    nz = gn_math(ng, "SUBTRACT", nz_r, 0.42, loc=(-120, -1000))

    tau_p = gn_math(ng, "POWER", tau, 0.60, loc=(-500, -340))
    z_lift = gn_math(ng, "MULTIPLY", tau_p, 0.98, loc=(-320, -340))
    nz_amp = gn_math(
        ng, "MULTIPLY", nz, gn_math(ng, "ADD", 0.55, gn_math(ng, "MULTIPLY", tau, 0.42, loc=(-320, -480)), loc=(-150, -480)),
        loc=(20, -460),
    )
    z_unmit = gn_math(ng, "ADD", z0, gn_math(ng, "ADD", z_lift, nz_amp, loc=(20, -340)), loc=(200, -360))

    # Chitosan starts gentle settling; PAC speeds micro-clumping; Anionic PAM makes large heavy flocs PLUNGE!
    settle_v = gn_math(
        ng,
        "ADD",
        gn_math(ng, "MULTIPLY", c1, 0.14, loc=(-500, 320)),
        gn_math(
            ng,
            "ADD",
            gn_math(ng, "MULTIPLY", c2, 0.30, loc=(-500, 440)),
            gn_math(ng, "MULTIPLY", c3, 0.96, loc=(-500, 560)),
            loc=(-320, 500),
        ),
        loc=(-140, 420),
    )
    puff = gn_math(ng, "MULTIPLY", gn_math(ng, "MINIMUM", tau, 0.36, loc=(-320, 260)), 0.40, loc=(-140, 260))
    fall_t = gn_math(ng, "POWER", gn_math(ng, "MAXIMUM", gn_math(ng, "SUBTRACT", tau, 0.24, loc=(-320, 640)), 0.0, loc=(-140, 640)), 1.28, loc=(40, 640))
    z_drop = gn_math(ng, "MULTIPLY", settle_v, fall_t, loc=(220, 520))
    z_treat = gn_math(ng, "SUBTRACT", gn_math(ng, "ADD", z0, puff, loc=(60, 280)), z_drop, loc=(380, 380))

    dose_blend = gn_math(ng, "MAXIMUM", c1, gn_math(ng, "MAXIMUM", c2, c3, loc=(220, 140)), loc=(380, 140))
    z_air = gn_math(
        ng,
        "ADD",
        gn_math(ng, "MULTIPLY", z_unmit, gn_math(ng, "SUBTRACT", 1.0, dose_blend, loc=(550, -80)), loc=(720, -200)),
        gn_math(ng, "MULTIPLY", z_treat, dose_blend, loc=(720, 220)),
        loc=(900, 20),
    )

    abs_y0 = gn_math(ng, "ABSOLUTE", y0, loc=(550, -480))
    in_rut_y = gn_map_range(
        ng,
        gn_math(ng, "ABSOLUTE", gn_math(ng, "SUBTRACT", abs_y0, 1.06, loc=(720, -480)), loc=(880, -480)),
        0.22,
        0.34,
        1.0,
        0.0,
        loc=(1040, -480),
    )
    z_floor = gn_math(ng, "ADD", -0.020, gn_math(ng, "MULTIPLY", in_rut_y, -0.078, loc=(1220, -480)), loc=(1380, -480))
    z_final = gn_math(ng, "MAXIMUM", z_air, z_floor, loc=(1560, -80))

    height_above = gn_math(ng, "SUBTRACT", z_air, z_floor, loc=(1560, -260))
    on_seabed = gn_map_range(ng, height_above, 0.0, 0.045, 1.0, 0.0, loc=(1740, -260))
    live_motion = gn_math(ng, "MULTIPLY", turb_keep, gn_math(ng, "SUBTRACT", 1.0, gn_math(ng, "MULTIPLY", on_seabed, 0.90, loc=(1740, -80)), loc=(1900, -80)), loc=(2060, -80))

    tau_capped = gn_math(ng, "MINIMUM", tau, gn_math(ng, "ADD", 1.1, gn_math(ng, "MULTIPLY", turb_keep, 14.0, loc=(550, -720)), loc=(720, -720)), loc=(900, -720))
    aft_wash = gn_math(ng, "MULTIPLY", gn_math(ng, "POWER", tau_capped, 0.55, loc=(1080, -720)), 0.70, loc=(1250, -720))
    x_turb = gn_math(ng, "MULTIPLY", nx, gn_math(ng, "MULTIPLY", live_motion, 2.2, loc=(1250, -860)), loc=(1420, -840))
    x_final = gn_math(ng, "ADD", x0, gn_math(ng, "ADD", aft_wash, x_turb, loc=(1580, -760)), loc=(1760, -760))

    y_spread = gn_math(
        ng, "MULTIPLY", y0,
        gn_math(ng, "MULTIPLY", gn_math(ng, "MULTIPLY", tau_capped, 0.34, loc=(1080, -980)), turb_keep, loc=(1250, -980)),
        loc=(1420, -980),
    )
    y_turb = gn_math(ng, "MULTIPLY", ny, gn_math(ng, "MULTIPLY", live_motion, 2.8, loc=(1250, -1120)), loc=(1420, -1120))
    y_final = gn_math(ng, "ADD", y0, gn_math(ng, "ADD", y_spread, y_turb, loc=(1580, -1040)), loc=(1760, -1040))

    final_pos = gn_comb_xyz(ng, x_final, y_final, z_final, loc=(1980, -440))

    set_pos = ng.nodes.new("GeometryNodeSetPosition")
    set_pos.location = (1820, 180)
    ng.links.new(pts.outputs["Points"], set_pos.inputs["Geometry"])
    ng.links.new(final_pos, set_pos.inputs["Position"])

    rnd_jit = ng.nodes.new("FunctionNodeRandomValue")
    rnd_jit.data_type = "FLOAT"
    rnd_jit.inputs["Min"].default_value = 0.0
    rnd_jit.inputs["Max"].default_value = 1.95
    rnd_jit.inputs["Seed"].default_value = 303
    rnd_jit.location = (1200, 420)

    # Keep background sediments as plain raw dark clay grains ONLY (no glowing chemical rings!)
    # Chemical bridging colors live exclusively on the zoomed-in HeroSlowMo cluster + Shot 3 diffuser jets!
    inst_idx_f = gn_math(ng, "MINIMUM", rnd_jit.outputs["Value"], 2.0, loc=(1860, 540))
    f2i = ng.nodes.new("FunctionNodeFloatToInt")
    f2i.rounding_mode = "FLOOR"
    f2i.location = (2020, 540)
    ng.links.new(inst_idx_f, f2i.inputs["Float"])

    rnd_sc = ng.nodes.new("FunctionNodeRandomValue")
    rnd_sc.data_type = "FLOAT"
    rnd_sc.inputs["Min"].default_value = 0.72
    rnd_sc.inputs["Max"].default_value = 1.48
    rnd_sc.inputs["Seed"].default_value = 404
    rnd_sc.location = (1540, 280)

    floc_grow = gn_math(ng, "ADD", 1.0, gn_math(ng, "MULTIPLY", dose_blend, 0.36, loc=(1540, 140)), loc=(1700, 140))
    base_sc = gn_math(
        ng, "MULTIPLY", born_mask,
        gn_math(ng, "MULTIPLY", rnd_sc.outputs["Value"], floc_grow, loc=(1800, 240)),
        loc=(1940, 240),
    )
    sc_xy = gn_math(ng, "MULTIPLY", base_sc, gn_math(ng, "ADD", 1.0, gn_math(ng, "MULTIPLY", on_seabed, 0.22, loc=(1900, -240)), loc=(2040, -180)), loc=(2180, 160))
    sc_z = gn_math(ng, "MULTIPLY", base_sc, gn_math(ng, "SUBTRACT", 1.0, gn_math(ng, "MULTIPLY", on_seabed, 0.52, loc=(1900, -360)), loc=(2040, -320)), loc=(2180, 20))
    scale_vec = gn_comb_xyz(ng, sc_xy, sc_xy, sc_z, loc=(2220, -120))

    rnd_rot0 = ng.nodes.new("FunctionNodeRandomValue")
    rnd_rot0.data_type = "FLOAT_VECTOR"
    rnd_rot0.inputs["Min"].default_value = (0.0, 0.0, 0.0)
    rnd_rot0.inputs["Max"].default_value = (6.28, 6.28, 6.28)
    rnd_rot0.inputs["Seed"].default_value = 505
    rnd_rot0.location = (1860, -560)

    spin = gn_math(ng, "MULTIPLY", tau_capped, gn_math(ng, "MULTIPLY", live_motion, 1.4, loc=(1860, -720)), loc=(2020, -720))
    rot_add = ng.nodes.new("ShaderNodeVectorMath")
    rot_add.operation = "ADD"
    rot_add.location = (2200, -560)
    ng.links.new(rnd_rot0.outputs["Value"], rot_add.inputs[0])
    ng.links.new(gn_comb_xyz(ng, spin, spin, spin, loc=(2040, -560)), rot_add.inputs[1])

    col_info = ng.nodes.new("GeometryNodeCollectionInfo")
    col_info.inputs["Collection"].default_value = floc_proto_col
    col_info.inputs["Separate Children"].default_value = True
    col_info.inputs["Reset Children"].default_value = True
    col_info.location = (2020, 380)

    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    inst.inputs["Pick Instance"].default_value = True
    inst.location = (2400, 140)
    ng.links.new(set_pos.outputs["Geometry"], inst.inputs["Points"])
    ng.links.new(col_info.outputs["Instances"], inst.inputs["Instance"])
    ng.links.new(f2i.outputs["Integer"], inst.inputs["Instance Index"])
    ng.links.new(rot_add.outputs["Vector"], inst.inputs["Rotation"])
    ng.links.new(scale_vec, inst.inputs["Scale"])

    ng.links.new(inst.outputs["Instances"], n_out.inputs["Geometry"])

    mod = sim_obj.modifiers.new(name="LagrangianFlocculation", type="NODES")
    mod.node_group = ng
    return sim_obj


def _build_syneresis_pore_water_droplets(fx_col, proto_root_col, crawler_root, mats):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.0085, location=(0, 0, 0))
    drop_proto = bpy.context.active_object
    drop_proto.name = "Proto_SyneresisWaterDrop"
    smooth_shade(drop_proto)
    drop_proto.data.materials.append(mats["expelled_water"])
    move_to_collection(drop_proto, proto_root_col)

    carrier = bpy.data.objects.new("Wake_ExpelledPoreWater_Droplets", bpy.data.meshes.new("Syneresis_M"))
    fx_col.objects.link(carrier)
    carrier.parent = crawler_root

    ng = bpy.data.node_groups.new("GN_SyneresisDroplets", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_out = ng.nodes.new("NodeGroupOutput")
    n_out.location = (960, 0)
    pts = ng.nodes.new("GeometryNodePoints")
    pts.inputs["Count"].default_value = 260
    pts.location = (-560, 160)

    time_n = ng.nodes.new("GeometryNodeInputSceneTime")
    time_n.location = (-820, -140)
    active = gn_map_range(ng, time_n.outputs["Frame"], float(PAM_START + 6), float(PAM_START + 30), 0.0, 1.0, loc=(-560, -280))

    rnd_phase = ng.nodes.new("FunctionNodeRandomValue")
    rnd_phase.data_type = "FLOAT"
    rnd_phase.inputs["Seed"].default_value = 616
    rnd_phase.location = (-820, 40)

    cyc = gn_math(
        ng, "FRACT",
        gn_math(ng, "ADD", rnd_phase.outputs["Value"], gn_math(ng, "MULTIPLY", time_n.outputs["Seconds"], 0.50, loc=(-620, -80)), loc=(-440, -20)),
        loc=(-260, -20),
    )

    rnd_xy = ng.nodes.new("FunctionNodeRandomValue")
    rnd_xy.data_type = "FLOAT_VECTOR"
    rnd_xy.inputs["Min"].default_value = (2.42, -1.04, 0.08)
    rnd_xy.inputs["Max"].default_value = (3.55, 1.04, 0.26)
    rnd_xy.inputs["Seed"].default_value = 717
    rnd_xy.location = (-440, 220)
    bx, by, bz = gn_sep_xyz(ng, rnd_xy.outputs["Value"], loc=(-240, 220))

    pz = gn_math(ng, "ADD", bz, gn_math(ng, "MULTIPLY", cyc, 0.58, loc=(-40, 80)), loc=(140, 140))
    px = gn_math(ng, "ADD", bx, gn_math(ng, "MULTIPLY", cyc, 0.42, loc=(-40, 220)), loc=(140, 260))
    ng.links.new(gn_comb_xyz(ng, px, by, pz, loc=(320, 180)), pts.inputs["Position"])

    bell = gn_math(ng, "SINE", gn_math(ng, "MULTIPLY", cyc, math.pi, loc=(-40, -140)), loc=(140, -140))
    sc = gn_math(ng, "MULTIPLY", bell, active, loc=(320, -180))
    sc_vec = gn_comb_xyz(ng, sc, sc, gn_math(ng, "MULTIPLY", sc, 1.25, loc=(480, -120)), loc=(620, -180))

    d_info = ng.nodes.new("GeometryNodeObjectInfo")
    d_info.inputs["Object"].default_value = drop_proto
    d_info.location = (480, -340)

    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    inst.location = (760, 80)
    ng.links.new(pts.outputs["Points"], inst.inputs["Points"])
    ng.links.new(d_info.outputs["Geometry"], inst.inputs["Instance"])
    ng.links.new(sc_vec, inst.inputs["Scale"])
    ng.links.new(inst.outputs["Instances"], n_out.inputs["Geometry"])

    mod = carrier.modifiers.new(name="SyneresisDroplets", type="NODES")
    mod.node_group = ng


def build_plume_and_flocculation_fx(crawler_root, nozzle_coords, proto_root_col, mats: dict) -> dict:
    fx_col = get_or_create_collection("04_Plume_And_Flocculation_FX")

    _build_volumetric_plume_clouds(fx_col, crawler_root, mats)
    _build_sequential_chemical_jets(fx_col, crawler_root, nozzle_coords, mats)

    floc_proto_col = _build_10_floc_stage_prototypes(proto_root_col, mats)
    floc_sim = _build_lagrangian_flocculation_gn(fx_col, floc_proto_col)
    _build_slowmo_cooperative_hero_cluster(fx_col, mats)

    return {
        "collection": fx_col,
        "floc_sim": floc_sim,
    }
