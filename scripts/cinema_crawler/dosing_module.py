"""
Film-Hero Rear-Mounted Settling-Solidification Dosing Module Builder.

Faithfully upgrades our website product models (scripts/build_crawler_dispenser.py & build_cartridges.py)
for close-up 1080p cinema shots while bolting seamlessly onto Crawler_Root's rear bulkhead:
  - Armored chamfered graphite/titanium saddle frame, hex mounting bolts, cooling fins & animated Telemetry LED bar
  - 3 Large Bayonet Reagent Cartridges (01 Chitosan / 02 Plant Starch / 03 Bentonite) with:
      * Machined titanium end-caps, 4 radial bayonet locking lugs, brass equalization hex ports
      * Slotted polycarbonate sight-glass windows + Stainless level graduation rings
      * Animated internal glowing reagent fluid columns that visibly drain in 1-2-3 firing order!
  - Tri-Channel Proportional Metering Manifold with 3 individual pulsing solenoid status rings & pressure gauges
  - Inline Wake Vortex Mixing Chamber coupling crawler slurry exhaust to diffuser header
  - Wide-Span 5-Port Titanium Benthic Wake Diffuser Bar (2.28 m wide) with 5 flared titanium/brass jet bells
  - Starboard 75 kHz / 300 kHz Dual ADCP & Optical Turbidity Array + animated volumetric cyan sonar scan cones
  - Top Dual Titanium ROV Recovery Bail & Wet-Mate Fiber-Optic Umbilical Junction
"""

import math
import bpy
from . import (
    FRAME_START,
    FRAME_END,
    SONAR_LOCK_FRAME,
    CHITOSAN_START,
    CHITOSAN_END,
    PAC_START,
    PAC_END,
    PAM_START,
    PAM_END,
)
from .utils import (
    get_or_create_collection,
    box,
    cyl,
    cone,
    tube_path,
    join_meshes,
    kf,
    set_interpolation,
)


def build_hero_dosing_module(crawler_root, mats: dict) -> dict:
    """Build and animate the Rear-Mounted Ternary Bio-Composite Dosing Module on Crawler_Root."""
    col = get_or_create_collection("03_Hero_Dosing_Module")

    # ── 1. Armored Rear Saddle Cradle, Cheek Plates & Telemetry Header ───────
    cradle = [
        # Main structural adapter plate bolted against crawler's rear bulkhead (x = 1.32)
        box("DosingAdapterPlate", (0.08, 1.50, 0.98), (1.34, 0.0, 0.96), mats["dark_steel"], bev=0.012),
        # Contoured top telemetry pressure hood above the 3 cartridges
        box("DosingTopVisor", (0.74, 1.52, 0.16), (1.72, 0.0, 1.54), mats["graphite_lid"], bev=0.028, seg=4),
        box("DosingGasketSeam", (0.71, 1.48, 0.035), (1.72, 0.0, 1.45), mats["liner"], bev=0.004),
        # Wide recessed telemetry LED status bezel facing aft (+X)
        box("TelemetryBezel", (0.045, 1.02, 0.075), (2.09, 0.0, 1.54), mats["dark_steel"], bev=0.008),
        box("TelemetryStrip", (0.028, 0.94, 0.036), (2.11, 0.0, 1.54), mats["telemetry_led"], bev=0.004),
        # Lower armored floor deck cradling the 3 cartridges & manifold
        box("DosingDeckShelf", (0.72, 1.50, 0.09), (1.72, 0.0, 0.68), mats["graphite"], bev=0.016),
    ]

    for sy in (-1, 1):
        # Armored side cheek pods with machined heat-sink fins & hex bolt rows
        cradle.extend([
            box(f"DosingCheek_{sy}", (0.76, 0.09, 0.94), (1.72, sy * 0.74, 1.06), mats["graphite"], bev=0.020),
            box(f"DosingGusset_{sy}", (0.36, 0.07, 0.34), (1.52, sy * 0.70, 0.56), mats["titanium"], bev=0.010),
        ])
        for fz in (0.86, 0.98, 1.10, 1.22):
            cradle.append(
                box(f"DosingHeatFin_{sy}_{fz}", (0.48, 0.03, 0.036), (1.74, sy * 0.79, fz), mats["dark_steel"], bev=0.004)
            )
        for bz in (0.58, 0.84, 1.10, 1.36):
            cradle.append(
                cyl(f"BulkheadBolt_{sy}_{bz}", 0.022, 0.06, (1.38, sy * 0.66, bz), mats["titanium"], axis="X", verts=6, bev=0.002)
            )

    join_meshes("Dosing_ArmoredHousing", cradle, col=col, parent=crawler_root)

    # ── 2. Three Hero Bayonet Reagent Cartridges with Animated Fluid Levels ──
    # Exact chemical sequence left-to-right across stern (Dec 20, 2026 report):
    #   Port (-Y):      01 Chitosan (0.5% — Ocean Cyan)
    #   Center (0):     02 PAC (10 mg/mL — Golden Amber-Yellow)
    #   Starboard (+Y): 03 Anionic PAM (25 mg/mL — Translucent Aqua-Emerald Silk)
    tank_configs = [
        ("Chitosan", -0.44, mats["tank_chitosan"], mats["fluid_chitosan"], CHITOSAN_START, CHITOSAN_END),
        ("PAC", 0.00, mats["tank_pac"], mats["fluid_pac"], PAC_START, PAC_END),
        ("AnionicPAM", 0.44, mats["tank_pam"], mats["fluid_pam"], PAM_START, PAM_END),
    ]
    tx = 1.76
    tz_c = 1.09  # Cartridge center Z (spans 0.74 .. 1.44)

    for name, ty, shell_mat, fluid_mat, f_start, f_end in tank_configs:
        # Outer tank shell constructed as upper/lower collars + side shell ribs + rear/front sight-glass windows
        # so the glowing internal reagent fluid column is clearly visible from rear & 3/4 camera angles!
        t_parts = [
            # Slotted composite outer jacket (left & right curved halves flanking the sight-glass window)
            box(f"{name}_JacketL", (0.25, 0.085, 0.56), (tx, ty - 0.088, tz_c), shell_mat, bev=0.026, seg=4),
            box(f"{name}_JacketR", (0.25, 0.085, 0.56), (tx, ty + 0.088, tz_c), shell_mat, bev=0.026, seg=4),
            cyl(f"{name}_CoreBack", 0.118, 0.56, (tx - 0.02, ty, tz_c), shell_mat, verts=36, bev=0.008),
            # Clean open sight-glass bay (no stippled dithered polycarbonate sleeve -> zero sparkly/bubbly grain!)

            # Machined Grade-5 Titanium top & bottom bayonet locking caps (matching cartridges.glb!)
            cyl(f"{name}_CapTop", 0.146, 0.068, (tx, ty, tz_c + 0.295), mats["titanium"], verts=44, bev=0.008),
            cyl(f"{name}_CapTopRing", 0.152, 0.018, (tx, ty, tz_c + 0.262), mats["dark_steel"], verts=44, bev=0.003),
            cyl(f"{name}_TopBrassPort", 0.038, 0.042, (tx, ty, tz_c + 0.340), mats["brass"], verts=6, bev=0.003),

            cyl(f"{name}_CapBot", 0.146, 0.068, (tx, ty, tz_c - 0.295), mats["titanium"], verts=44, bev=0.008),
            cyl(f"{name}_CapBotRing", 0.152, 0.018, (tx, ty, tz_c - 0.262), mats["dark_steel"], verts=44, bev=0.003),
            cyl(f"{name}_ORingCollar", 0.132, 0.028, (tx, ty, tz_c - 0.338), mats["rubber"], verts=36, bev=0.004),
            cyl(f"{name}_ValveStem", 0.052, 0.070, (tx, ty, tz_c - 0.365), mats["brass"], verts=24, bev=0.004),

            # 3 Dark-steel calibration level graduation rings across the sight glass
            cyl(f"{name}_GradHigh", 0.134, 0.011, (tx + 0.01, ty, tz_c + 0.14), mats["dark_steel"], verts=40, bev=0.002),
            cyl(f"{name}_GradMid", 0.134, 0.011, (tx + 0.01, ty, tz_c), mats["dark_steel"], verts=40, bev=0.002),
            cyl(f"{name}_GradLow", 0.134, 0.011, (tx + 0.01, ty, tz_c - 0.14), mats["dark_steel"], verts=40, bev=0.002),

            # Vertical dark-steel protective sight-glass retainer bars
            box(f"{name}_GuardL", (0.024, 0.022, 0.54), (tx + 0.132, ty - 0.068, tz_c), mats["dark_steel"], bev=0.004),
            box(f"{name}_GuardR", (0.024, 0.022, 0.54), (tx + 0.132, ty + 0.068, tz_c), mats["dark_steel"], bev=0.004),
        ]

        # 4 Radial Titanium Bayonet Locking Lugs on top & bottom caps
        for k in range(4):
            ang = k * (math.pi / 2.0) + math.pi / 4.0
            lx = tx + 0.150 * math.cos(ang)
            ly = ty + 0.150 * math.sin(ang)
            t_parts.append(
                box(f"{name}_LugT_{k}", (0.028, 0.038, 0.034), (lx, ly, tz_c + 0.295), mats["titanium"], bev=0.004, rot=(0, 0, ang))
            )
            t_parts.append(
                box(f"{name}_LugB_{k}", (0.028, 0.038, 0.034), (lx, ly, tz_c - 0.295), mats["titanium"], bev=0.004, rot=(0, 0, ang))
            )

        join_meshes(f"Dosing_Cartridge_{name}", t_parts, col=col, parent=crawler_root)

        # Animated Internal Glowing Reagent Fluid Column (pivoted at bottom z = tz_c - 0.24 so top meniscus drops!)
        f_height = 0.48
        z_bot = tz_c - 0.24
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.098, depth=f_height, location=(0, 0, f_height * 0.5))
        fluid_obj = bpy.context.active_object
        fluid_obj.name = f"Dosing_FluidColumn_{name}"
        # Bake mesh vertices upward so object origin sits right at bottom (0,0,0) -> scaling Z lowers top meniscus!
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
        fluid_obj.location = (tx + 0.020, ty, z_bot)
        fluid_obj.data.shade_smooth()
        fluid_obj.data.materials.append(fluid_mat)
        for existing in list(fluid_obj.users_collection):
            existing.objects.unlink(fluid_obj)
        col.objects.link(fluid_obj)
        fluid_obj.parent = crawler_root

        kf(fluid_obj, FRAME_START, sca=(1.0, 1.0, 0.96))
        kf(fluid_obj, f_start - 2, sca=(1.0, 1.0, 0.96))
        kf(fluid_obj, f_end, sca=(1.0, 1.0, 0.52))        # Fast visible level drop during primary burst!
        kf(fluid_obj, FRAME_END, sca=(1.0, 1.0, 0.28))    # Steady continuous dosing through 30s
        set_interpolation(fluid_obj, mode="BEZIER")

    # ── 3. Tri-Channel Proportional Metering Manifold & Solenoid Actuators ───
    manifold = [
        box("DosingManifoldRail", (0.18, 1.34, 0.16), (1.98, 0.0, 0.56), mats["dark_steel"], bev=0.014),
    ]
    for idx, (ty, sol_key) in enumerate(((-0.44, "solenoid_1"), (0.00, "solenoid_2"), (0.44, "solenoid_3"))):
        manifold.extend([
            cyl(f"PumpBarrel_{idx}", 0.072, 0.12, (2.10, ty, 0.56), mats["titanium"], axis="X", verts=28, bev=0.006),
            cyl(f"SolenoidCoil_{idx}", 0.052, 0.15, (2.15, ty, 0.56), mats["dark_steel"], axis="X", verts=24, bev=0.004),
            # Animated glowing solenoid valve indicator collar!
            cyl(f"SolenoidGlowRing_{idx}", 0.058, 0.026, (2.18, ty, 0.56), mats[sol_key], axis="X", verts=24, bev=0.002),
            cyl(f"SolenoidBrassHex_{idx}", 0.030, 0.18, (2.21, ty, 0.56), mats["brass"], axis="X", verts=6, bev=0.003),
            # Vertical stainless feed tube from cartridge check-valve into manifold
            cyl(f"CartridgeFeedTube_{idx}", 0.030, 0.18, (1.84, ty, 0.66), mats["titanium"], axis="Z", verts=18, bev=0.003),
            # Braided high-pressure jumper line curving down into central Wake Vortex Mixer
            tube_path(
                f"ManifoldToMixerHose_{idx}",
                [(2.04, ty, 0.48), (2.02, ty * 0.55, 0.40), (1.90, ty * 0.18, 0.36)],
                radius=0.020,
                mat=mats["titanium"],
                res=6,
            ),
        ])
    join_meshes("Dosing_TriChannelManifold", manifold, col=col, parent=crawler_root)

    # ── 4. Inline Wake Vortex Mixing Chamber & Crawler Exhaust Shroud ────────
    mixer = [
        cyl("VortexUpperFlange", 0.22, 0.05, (1.88, 0.0, 0.48), mats["titanium"], verts=36, bev=0.006),
        cyl("VortexChamberBody", 0.19, 0.24, (1.88, 0.0, 0.36), mats["dark_steel"], verts=36, bev=0.008),
        cyl("VortexBrassClamp", 0.205, 0.045, (1.88, 0.0, 0.36), mats["brass"], verts=36, bev=0.005),
        cyl("VortexLowerFlange", 0.21, 0.045, (1.88, 0.0, 0.24), mats["titanium"], verts=36, bev=0.006),
        # Twin large slurry-exhaust ducts from crawler rear bulkhead feeding vortex wake
        cyl("CrawlerExhaustMain", 0.165, 0.58, (1.56, 0.0, 0.36), mats["dark_steel"], axis="X", verts=32, bev=0.008),
        cyl("ExhaustBulkheadFlange", 0.20, 0.05, (1.32, 0.0, 0.36), mats["titanium"], axis="X", verts=32, bev=0.006),
        # Outlet feed neck supplying the wide-span 5-Port Diffuser Bar
        cyl("DiffuserFeedNeck", 0.095, 0.46, (2.14, 0.0, 0.34), mats["titanium"], axis="X", verts=24, bev=0.006),
    ]
    join_meshes("Dosing_WakeVortexMixer", mixer, col=col, parent=crawler_root)

    # ── 5. Wide-Span 5-Port Titanium Benthic Wake Diffuser Bar (2.28 m span) ─
    diff_x = 2.38
    diff_z = 0.34
    port_ys = (-0.88, -0.44, 0.00, 0.44, 0.88)

    diffuser = [
        cyl("DiffuserHeaderBar", 0.072, 2.24, (diff_x, 0.0, diff_z), mats["titanium"], axis="Y", verts=32, bev=0.008),
        cyl("DiffuserEndCapL", 0.088, 0.055, (diff_x, -1.12, diff_z), mats["dark_steel"], axis="Y", verts=28, bev=0.006),
        cyl("DiffuserEndCapR", 0.088, 0.055, (diff_x, 1.12, diff_z), mats["dark_steel"], axis="Y", verts=28, bev=0.006),
        box("DiffuserUpperGuard", (0.20, 2.20, 0.042), (diff_x, 0.0, diff_z + 0.085), mats["dark_steel"], bev=0.008),
        # Structural tie-struts bracing outer ends of 2.28 m diffuser bar back to crawler frame
        tube_path("DiffuserBraceL", [(1.92, -0.72, 0.52), (diff_x, -0.96, diff_z + 0.04)], 0.026, mats["dark_steel"], res=6),
        tube_path("DiffuserBraceR", [(1.92, 0.72, 0.52), (diff_x, 0.96, diff_z + 0.04)], 0.026, mats["dark_steel"], res=6),
    ]

    nozzle_local_coords = []
    for idx, dy in enumerate(port_ys):
        # Flared jet bells angled 22° aft (+X, -Z) directly into emerging benthic plume
        pitch = math.radians(-22.0)
        diffuser.extend([
            cone(
                f"DiffuserJetBell_{idx}",
                r1=0.078,
                r2=0.044,
                depth=0.11,
                loc=(diff_x + 0.022, dy, diff_z - 0.082),
                mat=mats["titanium"],
                verts=28,
                bev=0.004,
                rot_override=(0, pitch, 0),
            ),
            cyl(
                f"DiffuserNozzleRing_{idx}",
                0.082,
                0.026,
                (diff_x + 0.040, dy, diff_z - 0.128),
                mats["dark_steel"],
                verts=28,
                bev=0.003,
                rot_override=(0, pitch, 0),
            ),
            cyl(
                f"DiffuserBrassCore_{idx}",
                0.032,
                0.045,
                (diff_x + 0.038, dy, diff_z - 0.122),
                mats["brass"],
                verts=20,
                bev=0.002,
                rot_override=(0, pitch, 0),
            ),
        ])
        nozzle_local_coords.append((diff_x + 0.052, dy, diff_z - 0.145))

    join_meshes("Dosing_5PortDiffuserBar", diffuser, col=col, parent=crawler_root)

    # ── 6. Starboard 75 / 300 kHz Dual ADCP & Optical Turbidity Array ────────
    ax, ay, az = 1.82, 0.88, 1.10
    adcp = [
        box("AdcpFlangePad", (0.34, 0.06, 0.34), (ax, 0.80, az), mats["dark_steel"], bev=0.012),
        cyl("AdcpHousing", 0.128, 0.18, (ax, ay, az), mats["dark_steel"], axis="Y", verts=32, bev=0.008),
        cyl("AdcpTitaniumCollar", 0.142, 0.045, (ax, ay - 0.04, az), mats["titanium"], axis="Y", verts=32, bev=0.005),
        cyl("AdcpOuterShroud", 0.136, 0.055, (ax, ay + 0.08, az), mats["titanium"], axis="Y", verts=32, bev=0.005),
        cyl("AdcpSapphireWindow", 0.044, 0.022, (ax, ay + 0.105, az), mats["adcp_lens"], axis="Y", verts=24, bev=0.002),
    ]
    for k in range(4):
        ang = k * (math.pi / 2.0) + math.pi / 4.0
        tx_a = ax + 0.072 * math.cos(ang)
        tz_a = az + 0.072 * math.sin(ang)
        adcp.append(cyl(f"AdcpTransducerBezel_{k}", 0.034, 0.030, (tx_a, ay + 0.10, tz_a), mats["brass"], axis="Y", verts=20, bev=0.002))
        adcp.append(cyl(f"AdcpTransducerFace_{k}", 0.024, 0.018, (tx_a, ay + 0.11, tz_a), mats["adcp_lens"], axis="Y", verts=18, bev=0.001))

    join_meshes("Dosing_DualADCP_Pod", adcp, col=col, parent=crawler_root)
    # Floating detached cyan sonar cone meshes removed per user request.

    # ── 7. Top Dual Titanium ROV Recovery Bail & Wet-Mate Fiber Junction ─────
    bail_pts = [
        (1.74, -0.48, 1.58),
        (1.74, -0.48, 1.86),
        (1.74, -0.36, 1.96),
        (1.74, 0.36, 1.96),
        (1.74, 0.48, 1.86),
        (1.74, 0.48, 1.58),
    ]
    umb = [
        tube_path("Dosing_RovRecoveryBail", bail_pts, 0.036, mats["titanium"], res=8, spline_type="POLY"),
        cyl("BailLiftSleeve", 0.052, 0.22, (1.74, 0.0, 1.96), mats["brass"], axis="Y", verts=24, bev=0.006),
        box("BailMountL", (0.14, 0.15, 0.055), (1.74, -0.48, 1.63), mats["dark_steel"], bev=0.008),
        box("BailMountR", (0.14, 0.15, 0.055), (1.74, 0.48, 1.63), mats["dark_steel"], bev=0.008),
        # Wet-mateable power & fiber-optic junction routing forward to crawler deck
        box("WetMateJunctionBox", (0.26, 0.28, 0.11), (1.68, -0.18, 1.66), mats["dark_steel"], bev=0.012),
        cyl("WetMateTitaniumPlug", 0.052, 0.11, (1.68, -0.18, 1.75), mats["titanium"], axis="Z", verts=24, bev=0.005),
        cyl("WetMateBrassLock", 0.064, 0.032, (1.68, -0.18, 1.73), mats["brass"], axis="Z", verts=24, bev=0.003),
        cone("UmbStrainBoot", 0.046, 0.028, 0.11, (1.68, -0.18, 1.85), mats["rubber"], axis="Z", verts=20),
        tube_path(
            "DosingUmbilicalCable",
            [(1.68, -0.18, 1.89), (1.30, -0.22, 1.95), (0.55, -0.16, 1.74), (-0.15, -0.08, 1.76)],
            radius=0.026,
            mat=mats["rubber"],
            res=8,
        ),
    ]
    join_meshes("Dosing_RovBail_Umbilical", umb, col=col, parent=crawler_root)

    return {
        "collection": col,
        "nozzle_local_coords": nozzle_local_coords,
    }
