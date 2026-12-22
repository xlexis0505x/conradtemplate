"""
Film-Hero Curved Deep-Sea Polymetallic Nodule Mining Crawler Builder (V2 — Zero-Clip & Sculpted Curves).

Fixes & upgrades from user playblast review:
  1. Drive sprockets, rear idlers, bogie wheels, top rollers, AND lateral thrusters all apply
     joined rotation BEFORE keyframing -> circular side faces strictly parallel to ±Y, rolling
     smoothly around the true Y axle in sync with forward travel (-X)!
  2. Track chains shifted cleanly aft (frontmost chain tip = -1.646 m) while the curved Front
     Coandă Collector Head starts at x = -1.84 m -> guaranteed ~19 cm clear physical gap, ZERO clipping!
  3. Replaced boxy stacked cubes with sculpted multi-station lofted syntactic hull, curved S-profile
     Coandă collector hood, arched track fenders, pressurized cylindrical titanium battery pods,
     curved tubular exo-frame arches, pan-tilt ROV camera domes, and curved hydraulic lines.
"""

import math
import bpy
from . import FRAME_START, FRAME_END, CRAWLER_X_START, CRAWLER_X_END
from .utils import (
    get_or_create_collection,
    move_to_collection,
    smooth_shade,
    add_bevel,
    box,
    cyl,
    cone,
    torus,
    tube_path,
    join_meshes,
    kf,
    set_interpolation,
    add_fcurve_noise,
    gn_math,
    gn_sep_xyz,
    gn_comb_xyz,
)


def _loft_profile_along_x(name, stations, mat, col=None, parent=None, subdiv=1):
    """
    Create a smooth, curved industrial hull mesh by lofting rounded-octagonal cross-section
    profiles along X. Each station is (x, half_w, z_bot, z_top, shoulder_frac, crown_lift).
    """
    verts = []
    ring_len = 16
    for x, hw, zb, zt, sh, crown in stations:
        zc = 0.5 * (zb + zt)
        hh = 0.5 * (zt - zb)
        # 16-point superellipse-inspired rounded industrial cross-section (smooth shoulders, arched top)
        for i in range(ring_len):
            ang = 2.0 * math.pi * (i / float(ring_len))
            ca = math.cos(ang)
            sa = math.sin(ang)
            # Soft chamfered rectangle exponent (0.62 -> sleek curved industrial bevels)
            sy = math.copysign(abs(ca) ** (0.68 if sa > 0 else 0.52), ca)
            sz = math.copysign(abs(sa) ** 0.62, sa)
            y = sy * hw * (1.0 - (1.0 - sh) * max(0.0, sa) * 0.35)
            z = zc + sz * hh
            if sa > 0.1:
                z += crown * (1.0 - sy * sy) * sa
            verts.append((x, y, z))

    faces = []
    n_st = len(stations)
    for s in range(n_st - 1):
        r0 = s * ring_len
        r1 = (s + 1) * ring_len
        for i in range(ring_len):
            nxt = (i + 1) % ring_len
            faces.append((r0 + i, r0 + nxt, r1 + nxt, r1 + i))

    # Front & rear end-caps
    front_c = len(verts)
    x0, _, zb0, zt0, _, _ = stations[0]
    verts.append((x0, 0.0, 0.5 * (zb0 + zt0)))
    rear_c = len(verts)
    x1, _, zb1, zt1, _, _ = stations[-1]
    verts.append((x1, 0.0, 0.5 * (zb1 + zt1)))
    for i in range(ring_len):
        nxt = (i + 1) % ring_len
        faces.append((front_c, nxt, i))
        r_last = (n_st - 1) * ring_len
        faces.append((rear_c, r_last + i, r_last + nxt))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if subdiv > 0:
        mod = obj.modifiers.new("Subsurf", type="SUBSURF")
        mod.levels = subdiv
        mod.render_levels = subdiv
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    smooth_shade(obj)
    obj.data.materials.append(mat)
    if col is not None:
        move_to_collection(obj, col)
    if parent is not None:
        obj.parent = parent
    return obj


def _extrude_curve_band_y(name, xz_pts, width_y, thickness, mat, col=None, parent=None):
    """Extrude a smooth curved 2D X-Z spine (fender / Coandă hood) into a beveled solid across Y."""
    verts = []
    n = len(xz_pts)
    hy = width_y * 0.5
    ht = thickness * 0.5
    for i, (x, z) in enumerate(xz_pts):
        p_prev = xz_pts[max(0, i - 1)]
        p_next = xz_pts[min(n - 1, i + 1)]
        tx, tz = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tl = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / tl, tx / tl
        verts.append((x + nx * ht, -hy, z + nz * ht))
        verts.append((x + nx * ht, hy, z + nz * ht))
        verts.append((x - nx * ht, hy, z - nz * ht))
        verts.append((x - nx * ht, -hy, z - nz * ht))

    faces = []
    for i in range(n - 1):
        a = i * 4
        b = (i + 1) * 4
        for k in range(4):
            nk = (k + 1) % 4
            faces.append((a + k, a + nk, b + nk, b + k))
    faces.append((0, 3, 2, 1))
    last = (n - 1) * 4
    faces.append((last, last + 1, last + 2, last + 3))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    add_bevel(obj, min(0.010, thickness * 0.25), segments=2)
    smooth_shade(obj)
    obj.data.materials.append(mat)
    if col is not None:
        move_to_collection(obj, col)
    if parent is not None:
        obj.parent = parent
    return obj


def _create_closed_stadium_track_curve(name, x_front, x_rear, y_pos, z_center, radius, col, parent):
    pts = []
    arc_steps = 22
    for i in range(arc_steps + 1):
        a = -math.pi / 2.0 + math.pi * (i / float(arc_steps))
        pts.append((x_rear + radius * math.cos(a), y_pos, z_center + radius * math.sin(a)))
    for i in range(arc_steps + 1):
        a = math.pi / 2.0 + math.pi * (i / float(arc_steps))
        pts.append((x_front + radius * math.cos(a), y_pos, z_center + radius * math.sin(a)))

    curve = bpy.data.curves.new(name + "_Data", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 12
    spline = curve.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for idx, (px, py, pz) in enumerate(pts):
        spline.points[idx].co = (px, py, pz, 1.0)
    spline.use_cyclic_u = True

    obj = bpy.data.objects.new(name, curve)
    col.objects.link(obj)
    obj.parent = parent
    return obj


def _build_track_shoe_prototype(proto_col, mats):
    """Build one sculpted 0.56 m wide subsea grouser track shoe (local +X = tangent, +Z = outward)."""
    parts = [
        box("ShoePad", (0.142, 0.560, 0.032), (0.0, 0.0, 0.016), mats["rubber"], bev=0.008),
        box("GrouserA", (0.024, 0.540, 0.030), (-0.034, 0.0, 0.044), mats["dark_steel"], bev=0.005),
        box("GrouserB", (0.024, 0.540, 0.030), (0.034, 0.0, 0.044), mats["dark_steel"], bev=0.005),
        box("GrouserCenterCap", (0.030, 0.130, 0.010), (0.0, 0.0, 0.062), mats["titanium"], bev=0.003),
        box("ChainLinkL", (0.150, 0.044, 0.038), (0.0, -0.135, -0.016), mats["dark_steel"], bev=0.004),
        box("ChainLinkR", (0.150, 0.044, 0.038), (0.0, 0.135, -0.016), mats["dark_steel"], bev=0.004),
        cyl("ChainPin", 0.012, 0.340, (0.066, 0.0, -0.016), mats["titanium"], axis="Y", verts=16, bev=0.002),
    ]
    return join_meshes("Proto_TrackShoe", parts, col=proto_col)


def _attach_rolling_tracks_gn(carrier_obj, track_curve_obj, shoe_proto, crawler_root, perimeter: float, count: int = 36):
    ng = bpy.data.node_groups.new(f"GN_RollingTrack_{carrier_obj.name}", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_out = ng.nodes.new("NodeGroupOutput")
    n_out.location = (1120, 0)

    pts = ng.nodes.new("GeometryNodePoints")
    pts.inputs["Count"].default_value = count
    pts.location = (-720, 220)

    idx = ng.nodes.new("GeometryNodeInputIndex")
    idx.location = (-960, 40)
    base_fac = gn_math(ng, "DIVIDE", idx.outputs["Index"], float(count), loc=(-740, 40))

    cr_info = ng.nodes.new("GeometryNodeObjectInfo")
    cr_info.transform_space = "ORIGINAL"
    cr_info.inputs["Object"].default_value = crawler_root
    cr_info.location = (-960, -180)
    cx, _, _ = gn_sep_xyz(ng, cr_info.outputs["Location"], loc=(-740, -180))

    travel = gn_math(ng, "SUBTRACT", CRAWLER_X_START, cx, loc=(-540, -180))
    phase = gn_math(ng, "DIVIDE", travel, perimeter, loc=(-360, -180))
    raw_fac = gn_math(ng, "ADD", base_fac, phase, loc=(-180, -60))
    wrapped_fac = gn_math(ng, "FRACT", raw_fac, loc=(0, -60))

    curve_info = ng.nodes.new("GeometryNodeObjectInfo")
    curve_info.transform_space = "RELATIVE"
    curve_info.inputs["Object"].default_value = track_curve_obj
    curve_info.location = (-180, -280)

    sample = ng.nodes.new("GeometryNodeSampleCurve")
    sample.mode = "FACTOR"
    sample.location = (200, -140)
    ng.links.new(curve_info.outputs["Geometry"], sample.inputs["Curves"])
    ng.links.new(wrapped_fac, sample.inputs["Factor"])

    set_pos = ng.nodes.new("GeometryNodeSetPosition")
    set_pos.location = (440, 140)
    ng.links.new(pts.outputs["Points"], set_pos.inputs["Geometry"])
    ng.links.new(sample.outputs["Position"], set_pos.inputs["Position"])

    tx, _, tz = gn_sep_xyz(ng, sample.outputs["Tangent"], loc=(200, -380))
    neg_tx = gn_math(ng, "MULTIPLY", tx, -1.0, loc=(370, -440))
    out_norm = gn_comb_xyz(ng, tz, 0.0, neg_tx, loc=(520, -380))

    align_x = ng.nodes.new("FunctionNodeAlignRotationToVector")
    align_x.axis = "X"
    align_x.location = (520, -160)
    ng.links.new(sample.outputs["Tangent"], align_x.inputs["Vector"])

    align_z = ng.nodes.new("FunctionNodeAlignRotationToVector")
    align_z.axis = "Z"
    align_z.pivot_axis = "X"
    align_z.location = (710, -160)
    ng.links.new(align_x.outputs["Rotation"], align_z.inputs["Rotation"])
    ng.links.new(out_norm, align_z.inputs["Vector"])

    shoe_info = ng.nodes.new("GeometryNodeObjectInfo")
    shoe_info.inputs["Object"].default_value = shoe_proto
    shoe_info.location = (710, -380)

    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    inst.location = (920, 80)
    ng.links.new(set_pos.outputs["Geometry"], inst.inputs["Points"])
    ng.links.new(shoe_info.outputs["Geometry"], inst.inputs["Instance"])
    ng.links.new(align_z.outputs["Rotation"], inst.inputs["Rotation"])
    ng.links.new(inst.outputs["Instances"], n_out.inputs["Geometry"])

    mod = carrier_obj.modifiers.new(name="RollingTrackShoes", type="NODES")
    mod.node_group = ng


def _build_wheel_assembly(name, x, y, z, radius, width, is_sprocket, total_travel, mats, col, parent):
    """
    Build a rotating drive sprocket, idler drum, or bogie wheel whose circular face is
    STRICTLY perpendicular to the World Y axle (facing ±Y, NOT front/rear!).
    Crucial fix: bake joined rotation into vertices so object.rotation_euler starts at (0, 0, 0)
    and keyframing Y rotation spins cleanly in the X-Z plane!
    """
    parts = [
        cyl(f"{name}_Rim", radius, width, (0, 0, 0), mats["dark_steel"], axis="Y", verts=36, bev=0.008),
        cyl(f"{name}_DishOuter", radius * 0.78, width * 1.04, (0, 0, 0), mats["sled"], axis="Y", verts=32, bev=0.005),
        cyl(f"{name}_Hub", radius * 0.50, width * 1.12, (0, 0, 0), mats["titanium"], axis="Y", verts=24, bev=0.006),
        cyl(f"{name}_Cap", radius * 0.24, width * 1.20, (0, 0, 0), mats["brass"], axis="Y", verts=18, bev=0.003),
    ]
    for b in range(8):
        ang = b * (math.pi / 4.0)
        bx = radius * 0.36 * math.cos(ang)
        bz = radius * 0.36 * math.sin(ang)
        parts.append(
            cyl(f"{name}_Bolt_{b}", 0.013, width * 1.17, (bx, 0, bz), mats["dark_steel"], axis="Y", verts=12, bev=0.002)
        )

    if is_sprocket:
        # 12 machined radial drive sprocket teeth seated flush around the outer rim in the X-Z plane!
        for t in range(12):
            ang = t * (2.0 * math.pi / 12.0)
            tx = (radius + 0.020) * math.cos(ang)
            tz = (radius + 0.020) * math.sin(ang)
            parts.append(
                box(
                    f"{name}_Tooth_{t}",
                    (0.044, width * 0.68, 0.046),
                    (tx, 0, tz),
                    mats["titanium"],
                    bev=0.005,
                    rot=(0, -ang, 0),
                )
            )
    else:
        # Subtle recessed radial ribs on idler / bogie wheels so rolling motion is unmistakably visible!
        for r in range(6):
            ang = r * (math.pi / 3.0)
            rx = radius * 0.64 * math.cos(ang)
            rz = radius * 0.64 * math.sin(ang)
            parts.append(
                box(
                    f"{name}_Spoke_{r}",
                    (radius * 0.34, width * 1.07, 0.032),
                    (rx, 0, rz),
                    mats["titanium"],
                    bev=0.004,
                    rot=(0, -ang, 0),
                )
            )

    wheel = join_meshes(name, parts, col=col, parent=parent)
    # CRITICAL FIX: Apply rotation & scale so local Y == World Y axle (zero 90° flip when keyframed!)
    bpy.ops.object.select_all(action="DESELECT")
    wheel.select_set(True)
    bpy.context.view_layer.objects.active = wheel
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    wheel.location = (x, y, z)
    kf(wheel, FRAME_START, rot=(0.0, 0.0, 0.0))
    kf(wheel, FRAME_END, rot=(0.0, -total_travel / max(0.05, radius), 0.0))
    set_interpolation(wheel, mode="LINEAR")
    return wheel


def build_hero_mining_crawler(mats: dict, proto_col) -> dict:
    """Build the sculpted, curved 4.8 m × 2.8 m × 2.2 m Hero Deep-Sea Mining Crawler."""
    col = get_or_create_collection("02_Hero_Mining_Crawler")

    root = bpy.data.objects.new("Crawler_Root", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.8
    col.objects.link(root)

    kf(root, FRAME_START, loc=(CRAWLER_X_START, 0.0, 0.0), rot=(0.0, 0.0, 0.0))
    kf(root, FRAME_END, loc=(CRAWLER_X_END, 0.0, 0.0), rot=(0.0, 0.0, 0.0))
    set_interpolation(root, mode="LINEAR")
    add_fcurve_noise(root, "location", strengths=(0.0, 0.010, 0.012), scale=26.0, seed=11)
    add_fcurve_noise(root, "rotation_euler", strengths=(0.0045, 0.0060, 0.0030), scale=30.0, seed=23)

    total_travel = CRAWLER_X_START - CRAWLER_X_END  # 15.00 m

    # ── 1. Twin Articulated Caterpillar Track Pods (Zero Clipping!) ──────────
    # Track frontmost shoe tip = -1.24 - 0.34 - 0.062 = -1.642 m (well behind collector at -1.84 m!)
    # Track bottom grouser tip = 0.402 - 0.34 - 0.062 = 0.000 m (exact seabed contact!)
    x_front, x_rear = -1.24, 1.18
    z_track_c = 0.402
    r_track = 0.34
    straight_len = x_rear - x_front  # 2.42 m
    perimeter = 2.0 * straight_len + 2.0 * math.pi * r_track  # ~6.976 m

    shoe_proto = _build_track_shoe_prototype(proto_col, mats)

    undercarriage_parts = []
    for side_tag, sy in (("L", -1), ("R", 1)):
        ty = sy * 1.06
        t_curve = _create_closed_stadium_track_curve(
            f"TrackCurve_{side_tag}", x_front, x_rear, ty, z_track_c, r_track, col, root
        )
        t_carrier = bpy.data.objects.new(f"Crawler_TrackBelt_{side_tag}", bpy.data.meshes.new(f"TrackBelt_{side_tag}_M"))
        col.objects.link(t_carrier)
        t_carrier.parent = root
        _attach_rolling_tracks_gn(t_carrier, t_curve, shoe_proto, root, perimeter=perimeter, count=36)

        # Correctly oriented rotating Front Toothed Sprocket & Rear Tension Idler
        _build_wheel_assembly(
            f"DriveSprocket_{side_tag}", x_front, ty, z_track_c, 0.305, 0.42, True, total_travel, mats, col, root
        )
        _build_wheel_assembly(
            f"RearIdler_{side_tag}", x_rear, ty, z_track_c, 0.305, 0.42, False, total_travel, mats, col, root
        )
        # 5 Lower Dual-Bogie Road Wheels + 2 Upper Carrier Rollers
        for idx, bx in enumerate((-0.86, -0.44, -0.02, 0.40, 0.80)):
            _build_wheel_assembly(
                f"BogieWheel_{side_tag}_{idx}", bx, ty, 0.215, 0.145, 0.46, False, total_travel, mats, col, root
            )
            undercarriage_parts.append(
                box(f"BogieArm_{side_tag}_{idx}", (0.14, 0.50, 0.18), (bx, ty, 0.30), mats["sled"], bev=0.014)
            )
        for idx, ux in enumerate((-0.55, 0.48)):
            _build_wheel_assembly(
                f"TopRoller_{side_tag}_{idx}", ux, ty, 0.65, 0.088, 0.40, False, total_travel, mats, col, root
            )

        # Sculpted Track Side-Beam + Hydraulic Tensioner + Curved Hugging Arch Fenders!
        undercarriage_parts.extend([
            box(f"TrackBeam_{side_tag}", (2.52, 0.34, 0.28), (-0.03, ty, z_track_c), mats["sled"], bev=0.028, seg=4),
            box(f"TrackOuterGuard_{side_tag}", (2.18, 0.055, 0.18), (-0.03, ty + sy * 0.21, z_track_c), mats["graphite"], bev=0.016),
            cyl(f"TensionCyl_{side_tag}", 0.050, 0.52, (0.68, ty + sy * 0.24, z_track_c + 0.04), mats["dark_steel"], axis="X", bev=0.005),
            cyl(f"TensionRod_{side_tag}", 0.028, 0.38, (0.98, ty + sy * 0.24, z_track_c + 0.04), mats["chrome"], axis="X", bev=0.003),
        ])
        # Arched curved fender wrapping smoothly over front sprocket -> top run -> rear idler!
        fender_pts = []
        # Front curve (145° -> 90°)
        for k in range(8):
            a = math.radians(145.0 - k * (55.0 / 7.0))
            fender_pts.append((x_front + 0.44 * math.cos(a), z_track_c + 0.44 * math.sin(a)))
        # Top arched crown
        fender_pts.append((-0.55, 0.875))
        fender_pts.append((0.0, 0.885))
        fender_pts.append((0.55, 0.875))
        # Rear curve (90° -> 35°)
        for k in range(8):
            a = math.radians(90.0 - k * (55.0 / 7.0))
            fender_pts.append((x_rear + 0.44 * math.cos(a), z_track_c + 0.44 * math.sin(a)))
        fender = _extrude_curve_band_y(f"CurvedFender_{side_tag}", fender_pts, 0.62, 0.042, mats["dark_steel"])
        fender.location.y = ty
        undercarriage_parts.append(fender)

    for ax in (-1.02, -0.02, 0.88):
        undercarriage_parts.append(
            cyl(f"TitaniumCrossAxle_{ax}", 0.092, 2.08, (ax, 0.0, 0.41), mats["titanium"], axis="Y", verts=28, bev=0.006)
        )
    undercarriage_parts.append(
        box("BellySkidPan", (2.56, 1.44, 0.22), (-0.03, 0.0, 0.40), mats["sled"], bev=0.042, seg=4)
    )
    join_meshes("Crawler_UndercarriageFrame", undercarriage_parts, col=col, parent=root)

    # ── 2. Sculpted Curved Syntactic Buoyancy Hull & Industrial Details ──────
    # Sleek armored curved syntactic buoyancy hull (subtle curves, NOT puffy balloon!)
    buoy_stations = [
        (-1.62, 0.44, 0.98, 1.30, 0.88, 0.015),
        (-1.42, 0.64, 0.88, 1.46, 0.90, 0.032),
        (-1.02, 0.72, 0.82, 1.58, 0.92, 0.048),
        (-0.35, 0.73, 0.80, 1.62, 0.93, 0.056),
        (0.45, 0.72, 0.80, 1.60, 0.93, 0.052),
        (1.06, 0.69, 0.82, 1.54, 0.91, 0.038),
        (1.26, 0.64, 0.86, 1.48, 0.90, 0.025),
    ]
    _loft_profile_along_x("Crawler_CurvedBuoyancyHull", buoy_stations, mats["buoyancy"], col=col, parent=root, subdiv=0)

    core_stations = [
        (-1.48, 0.56, 0.52, 0.96, 0.90, 0.01),
        (-1.10, 0.70, 0.48, 1.00, 0.94, 0.01),
        (0.85, 0.70, 0.48, 1.00, 0.94, 0.01),
        (1.24, 0.64, 0.52, 0.98, 0.92, 0.01),
    ]
    _loft_profile_along_x("Crawler_CurvedCoreHull", core_stations, mats["graphite"], col=col, parent=root, subdiv=0)

    hull_parts = [
        box("RearDosingBulkhead", (0.12, 1.52, 1.02), (1.26, 0.0, 0.98), mats["dark_steel"], bev=0.028, seg=3),
        # Central raised cyclone separator housing behind riser turret
        cyl("CycloneHousing", 0.34, 0.44, (-0.18, 0.0, 1.66), mats["graphite_lid"], axis="Z", verts=36, bev=0.025),
        cyl("CycloneRing", 0.36, 0.055, (-0.18, 0.0, 1.84), mats["titanium"], axis="Z", verts=36, bev=0.008),
    ]

    for sy in (-1, 1):
        # Twin cylindrical Grade-5 titanium pressurized battery/avionics canisters on flanks (classic subsea look!)
        hull_parts.extend([
            cyl(f"PressurePodBody_{sy}", 0.145, 1.28, (-0.42, sy * 0.76, 0.84), mats["dark_steel"], axis="X", verts=28, bev=0.015),
            cyl(f"PressurePodCapF_{sy}", 0.155, 0.09, (-1.04, sy * 0.76, 0.84), mats["titanium"], axis="X", verts=28, bev=0.012),
            cyl(f"PressurePodCapR_{sy}", 0.155, 0.09, (0.20, sy * 0.76, 0.84), mats["titanium"], axis="X", verts=28, bev=0.012),
            cyl(f"PressurePodBandA_{sy}", 0.156, 0.04, (-0.68, sy * 0.76, 0.84), mats["hazard_amber"], axis="X", verts=28, bev=0.005),
            cyl(f"PressurePodBandB_{sy}", 0.156, 0.04, (-0.14, sy * 0.76, 0.84), mats["titanium"], axis="X", verts=28, bev=0.005),
        ])

        # Lateral Tunnel Thruster Shrouds (yaw stabilization)
        hull_parts.extend([
            cyl(f"ThrusterShroud_{sy}", 0.165, 0.22, (0.66, sy * 0.74, 0.80), mats["titanium"], axis="Y", verts=28, bev=0.012),
            cyl(f"ThrusterCavity_{sy}", 0.138, 0.16, (0.66, sy * 0.73, 0.80), mats["liner"], axis="Y", verts=24, bev=0.002),
        ])

        # Recessed side armor service panels + amber hazard trim along waist
        hull_parts.extend([
            box(f"SideServicePanel_{sy}", (1.36, 0.036, 0.24), (-0.18, sy * 0.725, 1.28), mats["graphite_lid"], bev=0.010),
            box(f"SideHazardTrim_{sy}", (0.76, 0.044, 0.055), (-0.52, sy * 0.738, 1.28), mats["hazard_amber"], bev=0.008),
        ])
        for rx_b in (-0.78, -0.42, -0.06, 0.30):
            hull_parts.append(cyl(f"SidePanelBolt_{sy}_{rx_b}", 0.014, 0.045, (rx_b, sy * 0.74, 1.38), mats["titanium"], axis="Y", verts=12, bev=0.002))

        # Curved Tubular Titanium Exo-Frame Roll Arches — both ends bolted cleanly INTO hull!
        arch_pts = [
            (-1.34, sy * 0.52, 1.22),
            (-1.16, sy * 0.58, 1.66),
            (-0.48, sy * 0.60, 1.78),
            (0.45, sy * 0.59, 1.76),
            (1.08, sy * 0.56, 1.56),
            (1.18, sy * 0.52, 1.24),
        ]
        hull_parts.append(tube_path(f"CurvedExoRail_{sy}", arch_pts, 0.030, mats["titanium"], res=8, spline_type="BEZIER"))
        for px in (-0.82, 0.05, 0.78):
            hull_parts.append(cyl(f"ExoStanchion_{sy}_{px}", 0.025, 0.22, (px, sy * 0.60, 1.71), mats["dark_steel"], axis="Z", bev=0.004))

        # Lift padeyes + amber safety shackles
        hull_parts.extend([
            box(f"LiftPadeye_{sy}", (0.14, 0.04, 0.15), (-0.82, sy * 0.48, 1.74), mats["titanium"], bev=0.010),
            torus(f"LiftShackle_{sy}", 0.052, 0.015, (-0.82, sy * 0.48, 1.82), mats["hazard_amber"], axis="X"),
        ])

        # Curved braided hydraulic hose bundles running from hull waist into collector arms
        for h_idx, h_off in enumerate((-0.02, 0.035)):
            h_pts = [
                (0.75, sy * (0.44 + h_off), 1.60),
                (-0.45, sy * (0.46 + h_off), 1.70),
                (-1.38, sy * (0.50 + h_off), 1.34),
                (-1.82, sy * (0.62 + h_off), 0.76),
            ]
            hull_parts.append(tube_path(f"HydHose_{sy}_{h_idx}", h_pts, 0.017, mats["rubber"], res=6))

        # Rear mounting cradle arms for the Dosing Module
        hull_parts.append(
            box(f"RearCradleArm_{sy}", (0.94, 0.14, 0.18), (1.66, sy * 0.70, 0.56), mats["sled"], bev=0.020)
        )

    for cx_bar in (-1.12, 0.96):
        hull_parts.append(
            cyl(f"CrashArchCross_{cx_bar}", 0.028, 1.20, (cx_bar, 0.0, 1.76 if cx_bar < 0 else 1.69), mats["titanium"], axis="Y", bev=0.004)
        )

    # Top Navigation Mast + Strobe Beacon + Forward Twin Pan-Tilt Camera Domes
    hull_parts.extend([
        cyl("NavMast", 0.025, 0.48, (0.54, -0.44, 1.92), mats["titanium"], axis="Z", bev=0.004),
        cyl("NavStrobeBase", 0.042, 0.06, (0.54, -0.44, 2.18), mats["dark_steel"], axis="Z", bev=0.004),
        cyl("NavStrobeLens", 0.036, 0.085, (0.54, -0.44, 2.24), mats["strobe"], axis="Z", bev=0.008),
    ])
    for sy in (-1, 1):
        hull_parts.extend([
            cyl(f"ROVCamStalk_{sy}", 0.022, 0.18, (-1.42, sy * 0.34, 1.56), mats["dark_steel"], axis="Z", bev=0.003),
            cyl(f"ROVCamPod_{sy}", 0.062, 0.12, (-1.45, sy * 0.34, 1.66), mats["titanium"], axis="X", bev=0.010),
            cyl(f"ROVCamLens_{sy}", 0.042, 0.025, (-1.51, sy * 0.34, 1.66), mats["adcp_lens"], axis="X", bev=0.004),
        ])

    # Curved Central Slurry Transfer Conduit feeding up into the Cyclone Riser Turret
    riser_deck_pts = [
        (-1.98, 0.0, 0.56),
        (-1.74, 0.0, 0.88),
        (-1.26, 0.0, 1.48),
        (-0.76, 0.0, 1.78),
        (-0.22, 0.0, 1.84),
    ]
    hull_parts.extend([
        tube_path("SlurryCurvedConduit", riser_deck_pts, 0.132, mats["titanium"], res=12, spline_type="BEZIER"),
        cyl("SlurryCollarA", 0.165, 0.07, (-0.76, 0.0, 1.78), mats["brass"], axis="X", bev=0.008),
        cyl("RiserTurretFlange", 0.27, 0.065, (-0.18, 0.0, 1.94), mats["titanium"], axis="Z", bev=0.010),
    ])
    join_meshes("Crawler_Superstructure", hull_parts, col=col, parent=root)

    # Correctly oriented spinning lateral thruster propellers (baked Y-axis orientation!)
    for sy in (-1, 1):
        prop_parts = [cyl(f"PropHub_{sy}", 0.036, 0.10, (0, 0, 0), mats["brass"], axis="Y", bev=0.004)]
        for b in range(4):
            ang = b * (math.pi / 2.0)
            prop_parts.append(
                box(
                    f"PropBlade_{sy}_{b}",
                    (0.044, 0.014, 0.122),
                    (0.062 * math.cos(ang), 0, 0.062 * math.sin(ang)),
                    mats["titanium"],
                    bev=0.002,
                    rot=(0.35, -ang, 0),
                )
            )
        prop = join_meshes(f"Crawler_LateralProp_{sy}", prop_parts, col=col, parent=root)
        bpy.ops.object.select_all(action="DESELECT")
        prop.select_set(True)
        bpy.context.view_layer.objects.active = prop
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        prop.location = (0.66, sy * 0.76, 0.80)
        kf(prop, FRAME_START, rot=(0.0, 0.0, 0.0))
        kf(prop, FRAME_END, rot=(0.0, sy * 88.0, 0.0))
        set_interpolation(prop, mode="LINEAR")

    # ── 3. Curved Front Coandă Collector Head (19 cm CLEAR ahead of chains!) ──
    # Rearmost cheek edge = -1.84 m vs frontmost track chain tip = -1.642 m! ZERO CLIPPING!
    hood_curve_pts = [
        (-2.58, 0.16),
        (-2.50, 0.34),
        (-2.34, 0.48),
        (-2.12, 0.56),
        (-1.86, 0.58),
    ]
    collector_parts = [
        _extrude_curve_band_y("CoandaCurvedHood", hood_curve_pts, 2.40, 0.075, mats["graphite_lid"]),
        box("CollectorTitaniumLip", (0.22, 2.48, 0.068), (-2.56, 0.0, 0.085), mats["titanium"], bev=0.014, rot=(0, 0.14, 0)),
        box("CollectorSuctionThroat", (0.34, 2.26, 0.24), (-2.26, 0.0, 0.22), mats["liner"], bev=0.012, rot=(0, 0.18, 0)),
        cyl("CoandaManifoldBar", 0.048, 2.38, (-2.52, 0.0, 0.34), mats["titanium"], axis="Y", verts=28, bev=0.006),
    ]
    for ny in (-1.02, -0.73, -0.44, -0.15, 0.15, 0.44, 0.73, 1.02):
        collector_parts.append(
            cone(f"CoandaJetNozzle_{ny}", 0.030, 0.015, 0.075, (-2.56, ny, 0.29), mats["brass"],
                 rot_override=(0, math.radians(36), 0), bev=0.002)
        )
    for ty in (-1.02, -0.82, -0.62, -0.42, -0.21, 0.0, 0.21, 0.42, 0.62, 0.82, 1.02):
        collector_parts.append(
            box(f"IntakeTine_{ty}", (0.30, 0.030, 0.18), (-2.48, ty, 0.17), mats["titanium"], bev=0.006, rot=(0, 0.18, 0))
        )
    for sy in (-1, 1):
        # Curved hydraulic twin lift arms seated cleanly inside collector cheeks & hull!
        collector_parts.extend([
            box(f"CollectorCheek_{sy}", (0.72, 0.068, 0.44), (-2.20, sy * 1.22, 0.28), mats["dark_steel"], bev=0.026, seg=3),
            box(f"CollectorHazard_{sy}", (0.48, 0.074, 0.072), (-2.22, sy * 1.225, 0.38), mats["hazard_amber"], bev=0.010),
            tube_path(
                f"CollectorLiftArm_{sy}",
                [(-1.26, sy * 0.58, 0.88), (-1.62, sy * 0.60, 0.70), (-1.94, sy * 0.66, 0.48)],
                0.056,
                mats["sled"],
                res=8,
            ),
            cyl(f"LiftCylBarrel_{sy}", 0.072, 0.56, (-1.54, sy * 0.44, 0.80), mats["dark_steel"],
                rot_override=(0, math.radians(56), 0), verts=24, bev=0.006),
            cyl(f"LiftCylPiston_{sy}", 0.044, 0.52, (-1.82, sy * 0.44, 0.62), mats["chrome"],
                rot_override=(0, math.radians(56), 0), verts=20, bev=0.004),
        ])
    for n_idx, ny in enumerate((-0.86, -0.54, -0.22, 0.08, 0.38, 0.68, 0.94)):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2,
            radius=0.050,
            location=(-2.46 + (n_idx % 3) * 0.055, ny, 0.11 + (n_idx % 2) * 0.052),
        )
        tn = bpy.context.active_object
        tn.scale = (1.15, 0.95, 0.62)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        smooth_shade(tn)
        tn.data.materials.append(mats["nodule"])
        collector_parts.append(tn)

    collector_obj = join_meshes("Crawler_FrontCollectorHead", collector_parts, col=col, parent=root)

    coanda_vol = box(
        "Crawler_CoandaJetMist", (0.50, 2.40, 0.30), (-2.58, 0.0, 0.17), mats["vol_coanda"], bev=0.0, col=col, parent=root
    )
    coanda_vol.display_type = "WIRE"

    # ── 4. Low-Profile Capped Cyclone Turret (vertical riser tube removed per user request) ──
    cap_parts = [
        cyl("TurretBlankingCap", 0.285, 0.055, (-0.18, 0.0, 1.98), mats["dark_steel"], axis="Z", verts=32, bev=0.010),
        cyl("TurretLiftBoss", 0.095, 0.06, (-0.18, 0.0, 2.025), mats["brass"], axis="Z", verts=20, bev=0.006),
    ]
    join_meshes("Crawler_TurretCap", cap_parts, col=col, parent=root)

    # ── 5. Practical Subsea Volumetric LED Headlights & Rear Wake Floods ─────
    lamp_parts = []
    lights_created = []

    # Curved titanium headlamp light-bar brow protruding cleanly forward of nose (-1.68 m)
    lamp_parts.append(
        tube_path("FrontLightBarArch", [(-1.62, -0.58, 1.32), (-1.78, -0.26, 1.34), (-1.78, 0.26, 1.34), (-1.62, 0.58, 1.32)],
                  0.030, mats["titanium"], res=8)
    )
    for idx, ly in enumerate((-0.48, -0.16, 0.16, 0.48)):
        lx, lz = -1.78, 1.34
        lamp_parts.extend([
            cyl(f"FrontLampBody_{idx}", 0.082, 0.15, (lx, ly, lz), mats["dark_steel"], axis="X", verts=24, bev=0.008),
            cyl(f"FrontLampBezel_{idx}", 0.090, 0.034, (lx - 0.072, ly, lz), mats["titanium"], axis="X", verts=24, bev=0.005),
            cyl(f"FrontLampLens_{idx}", 0.072, 0.020, (lx - 0.086, ly, lz), mats["headlight"], axis="X", verts=20, bev=0.003),
        ])
        is_outer = abs(ly) > 0.35
        s_data = bpy.data.lights.new(f"SubseaSpot_Front_{idx}", type="SPOT")
        s_data.energy = 2600.0 if is_outer else 3800.0
        s_data.color = (0.84, 0.95, 1.0)
        s_data.spot_size = math.radians(60.0 if is_outer else 38.0)
        s_data.spot_blend = 0.46
        s_data.shadow_soft_size = 0.10
        s_obj = bpy.data.objects.new(f"SubseaSpot_Front_{idx}", s_data)
        col.objects.link(s_obj)
        s_obj.parent = root
        s_obj.location = (lx - 0.11, ly, lz)
        yaw = (0.14 if ly < 0 else -0.14) if is_outer else 0.0
        s_obj.rotation_euler = (0.0, math.radians(72.0), yaw)
        lights_created.append(s_obj)

    for idx, sy in enumerate((-1, 1)):
        rx, ry, rz = 1.12, sy * 0.56, 1.72
        lamp_parts.extend([
            cyl(f"RearFloodBody_{idx}", 0.078, 0.14, (rx, ry, rz), mats["dark_steel"],
                rot_override=(0, math.radians(-42), 0), verts=24, bev=0.008),
            cyl(f"RearFloodBezel_{idx}", 0.086, 0.030, (rx + 0.056, ry, rz - 0.048), mats["titanium"],
                rot_override=(0, math.radians(-42), 0), verts=24, bev=0.005),
            cyl(f"RearFloodLens_{idx}", 0.068, 0.018, (rx + 0.066, ry, rz - 0.056), mats["rear_flood"],
                rot_override=(0, math.radians(-42), 0), verts=20, bev=0.003),
        ])
        r_data = bpy.data.lights.new(f"SubseaFlood_RearWake_{idx}", type="SPOT")
        r_data.energy = 1150.0
        r_data.color = (0.86, 0.96, 1.0)
        r_data.spot_size = math.radians(74.0)
        r_data.spot_blend = 0.50
        r_data.shadow_soft_size = 0.12
        r_obj = bpy.data.objects.new(f"SubseaFlood_RearWake_{idx}", r_data)
        col.objects.link(r_obj)
        r_obj.parent = root
        r_obj.location = (rx + 0.08, ry, rz - 0.07)
        r_obj.rotation_euler = (sy * math.radians(-10.0), math.radians(-52.0), 0.0)
        lights_created.append(r_obj)

    join_meshes("Crawler_SubseaLampHousings", lamp_parts, col=col, parent=root)

    return {
        "collection": col,
        "root": root,
        "collector": collector_obj,
        "lights": lights_created,
    }
