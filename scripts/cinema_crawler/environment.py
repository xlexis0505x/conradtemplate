"""
4,200 m Abyssal Plain Environment Builder (Clarion-Clipperton / Cook Islands Nodule Deposit).

Includes:
  1. High-resolution undulating pelagic clay seafloor (48 m × 36 m)
  2. Live Geometry Nodes Dynamic Track Ruts & Collector Skim Swath driven by Crawler_Root
  3. 5 Botryoidal Polymetallic Manganese Nodule prototypes + 4,500-instance Geometry Nodes field
     with real-time collector harvesting (nodules vanish cleanly as the front scoop passes!)
  4. Delicate abyssal stalked glass sponges (Hexactinellida) thriving unsmothered outside the track lane
  5. Bounded volumetric deep-ocean water column + 4,500 drifting marine snow particles
"""

import math
import random
import bpy
from .utils import (
    get_or_create_collection,
    move_to_collection,
    smooth_shade,
    tube_path,
    cone,
    gn_math,
    gn_sep_xyz,
    gn_comb_xyz,
    gn_map_range,
)


def terrain_base_z(x: float, y: float) -> float:
    """
    Gentle abyssal bathymetry: keeps the central crawler corridor (|y| < 1.8 m) near z ≈ 0
    for rock-solid track contact while rising into realistic abyssal swells on outer flanks.
    """
    flank = min(1.0, max(0.0, (abs(y) - 1.65) / 5.5))
    swell = (
        0.42 * math.sin(x * 0.19 + 0.5) * math.cos(y * 0.22)
        + 0.24 * math.cos(x * 0.43 - y * 0.35)
        + 0.08 * math.sin(x * 1.15 + y * 0.95)
    )
    ripple = 0.016 * math.sin(x * 2.6 + y * 1.4) + 0.010 * math.cos(x * 4.3 - y * 3.1)
    valley_lift = 0.65 * (flank ** 1.5)
    return flank * swell + valley_lift + ripple


def _build_seabed_mesh(col, mat_seabed):
    """Create a 48 m × 36 m grid subdivided densely along the crawler path for crisp track ruts."""
    nx, ny = 240, 170
    x_min, x_max = -22.0, 26.0
    y_min, y_max = -18.0, 18.0

    verts = []
    for iy in range(ny + 1):
        ty = iy / float(ny)
        # Non-linear Y spacing: denser inside |y| < 3.5 m where tracks & settled flocs sit!
        sy = (ty - 0.5) * 2.0  # -1..1
        y = (0.35 * sy + 0.65 * (sy ** 3)) * 18.0
        for ix in range(nx + 1):
            tx = ix / float(nx)
            x = x_min + (x_max - x_min) * tx
            z = terrain_base_z(x, y)
            verts.append((x, y, z))

    faces = []
    stride = nx + 1
    for iy in range(ny):
        row0 = iy * stride
        row1 = (iy + 1) * stride
        for ix in range(nx):
            faces.append((row0 + ix, row0 + ix + 1, row1 + ix + 1, row1 + ix))

    mesh = bpy.data.meshes.new("Abyssal_Seabed_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()

    obj = bpy.data.objects.new("Abyssal_Seabed", mesh)
    col.objects.link(obj)
    smooth_shade(obj)
    obj.data.materials.append(mat_seabed)
    return obj


def _attach_dynamic_track_ruts_gn(seabed_obj, crawler_root):
    """
    Live Geometry Nodes modifier carving twin caterpillar grouser ruts (-11.5 cm),
    raised mud side-berms (+5.8 cm), and a central harvested skim trough behind Crawler_Root.
    """
    ng = bpy.data.node_groups.new("GN_DynamicTrackRuts", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_in = ng.nodes.new("NodeGroupInput")
    n_in.location = (-1400, 0)
    n_out = ng.nodes.new("NodeGroupOutput")
    n_out.location = (900, 0)

    pos = ng.nodes.new("GeometryNodeInputPosition")
    pos.location = (-1380, -220)
    px, py, _ = gn_sep_xyz(ng, pos.outputs["Position"], loc=(-1180, -220))

    obj_info = ng.nodes.new("GeometryNodeObjectInfo")
    obj_info.transform_space = "ORIGINAL"
    obj_info.inputs["Object"].default_value = crawler_root
    obj_info.location = (-1380, 260)
    cx, _, _ = gn_sep_xyz(ng, obj_info.outputs["Location"], loc=(-1180, 260))

    # dx = px - cx -> positive behind crawler center (since crawler travels toward -X)
    dx = gn_math(ng, "SUBTRACT", px, cx, loc=(-940, 120))

    # Track contact starts at dx > -1.32 m (front sprocket shifted aft to -1.24)
    track_passed = gn_map_range(ng, dx, -1.36, -0.58, 0.0, 1.0, loc=(-720, 200))
    # Collector mouth passes earlier at dx > -2.56 m
    scoop_passed = gn_map_range(ng, dx, -2.62, -2.18, 0.0, 1.0, loc=(-720, -20))

    abs_y = gn_math(ng, "ABSOLUTE", py, loc=(-940, -240))
    # Twin tracks centered at |Y| = 1.06 m, half-width = 0.28 m
    dist_track = gn_math(ng, "ABSOLUTE", gn_math(ng, "SUBTRACT", abs_y, 1.06, loc=(-760, -240)), loc=(-580, -240))

    in_rut = gn_map_range(ng, dist_track, 0.24, 0.34, 1.0, 0.0, loc=(-380, -180))
    # Periodic grouser cleat imprints along X
    rib_sin = gn_math(ng, "SINE", gn_math(ng, "MULTIPLY", px, 27.0, loc=(-580, -400)), loc=(-400, -400))
    rib_amp = gn_math(ng, "MULTIPLY", rib_sin, 0.018, loc=(-220, -400))
    rut_depth = gn_math(ng, "ADD", -0.115, rib_amp, loc=(-60, -320))
    dz_rut = gn_math(ng, "MULTIPLY", track_passed, gn_math(ng, "MULTIPLY", in_rut, rut_depth, loc=(110, -240)), loc=(280, -180))

    # Raised squeezed mud berms flanking track edges (dist_track in 0.31 .. 0.56)
    berm_in = gn_map_range(ng, dist_track, 0.28, 0.39, 0.0, 1.0, loc=(-380, -520))
    berm_out = gn_map_range(ng, dist_track, 0.39, 0.58, 1.0, 0.0, loc=(-380, -680))
    berm_profile = gn_math(ng, "MULTIPLY", berm_in, berm_out, loc=(-160, -600))
    dz_berm = gn_math(
        ng,
        "MULTIPLY",
        track_passed,
        gn_math(ng, "MULTIPLY", berm_profile, 0.062, loc=(40, -600)),
        loc=(240, -520),
    )

    # Central collector skim swath (|Y| < 0.68 m)
    in_swath = gn_map_range(ng, abs_y, 0.56, 0.72, 1.0, 0.0, loc=(-380, 20))
    dz_swath = gn_math(
        ng, "MULTIPLY", scoop_passed, gn_math(ng, "MULTIPLY", in_swath, -0.036, loc=(-140, 20)), loc=(120, 20)
    )

    dz_total = gn_math(ng, "ADD", gn_math(ng, "ADD", dz_rut, dz_berm, loc=(450, -300)), dz_swath, loc=(600, -140))
    offset_vec = gn_comb_xyz(ng, 0.0, 0.0, dz_total, loc=(660, -20))

    set_pos = ng.nodes.new("GeometryNodeSetPosition")
    set_pos.location = (760, 80)
    ng.links.new(n_in.outputs["Geometry"], set_pos.inputs["Geometry"])
    ng.links.new(offset_vec, set_pos.inputs["Offset"])
    ng.links.new(set_pos.outputs["Geometry"], n_out.inputs["Geometry"])

    mod = seabed_obj.modifiers.new(name="DynamicTrackRuts", type="NODES")
    mod.node_group = ng


def _build_nodule_prototypes(proto_col, mat_nodule):
    """Create 5 organic botryoidal polymetallic manganese nodule prototypes (6–11 cm)."""
    protos = []
    for k in range(5):
        random.seed(700 + k * 31)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.048, location=(0, 0, -50.0))
        nod = bpy.context.active_object
        nod.name = f"Proto_Nodule_{k}"
        # Deform vertices into realistic lumpy cauliflower/potato seabed concretions
        p1 = random.uniform(2.5, 4.2)
        p2 = random.uniform(3.2, 5.5)
        sx = random.uniform(0.85, 1.30)
        sy = random.uniform(0.80, 1.22)
        sz = random.uniform(0.50, 0.68)  # oblate seabed potato shape
        for v in nod.data.vertices:
            x, y, z = v.co.x, v.co.y, v.co.z
            lump = (
                1.0
                + 0.16 * math.sin(x * 85.0 * p1 + k) * math.cos(y * 80.0 * p2)
                + 0.11 * math.cos(z * 110.0 + x * 65.0)
            )
            v.co.x = x * sx * lump
            v.co.y = y * sy * lump
            v.co.z = z * sz * lump
        nod.data.update()
        # Reset origin to (0,0,0) before moving to hidden collection
        nod.location = (0.0, 0.0, 0.0)
        smooth_shade(nod)
        nod.data.materials.append(mat_nodule)
        move_to_collection(nod, proto_col)
        protos.append(nod)
    return protos


def _attach_nodule_field_gn(seabed_obj, env_col, proto_col, crawler_root):
    """
    Create a dedicated Nodule Field object referencing Seabed geometry and scattering ~4,500
    polymetallic nodules, automatically harvesting any nodule swept under the front collector head!
    """
    mesh = bpy.data.meshes.new("NoduleField_CarrierMesh")
    field_obj = bpy.data.objects.new("Polymetallic_Nodule_Deposit", mesh)
    env_col.objects.link(field_obj)

    ng = bpy.data.node_groups.new("GN_PolymetallicNoduleField", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_in = ng.nodes.new("NodeGroupInput")
    n_in.location = (-1300, 0)
    n_out = ng.nodes.new("NodeGroupOutput")
    n_out.location = (980, 0)

    sb_info = ng.nodes.new("GeometryNodeObjectInfo")
    sb_info.transform_space = "ORIGINAL"
    sb_info.inputs["Object"].default_value = seabed_obj
    sb_info.location = (-1250, 200)

    dist = ng.nodes.new("GeometryNodeDistributePointsOnFaces")
    dist.distribute_method = "POISSON"
    dist.inputs["Distance Min"].default_value = 0.16
    dist.inputs["Density Max"].default_value = 4.2
    dist.inputs["Seed"].default_value = 42
    dist.location = (-980, 200)
    ng.links.new(sb_info.outputs["Geometry"], dist.inputs["Mesh"])

    pos = ng.nodes.new("GeometryNodeInputPosition")
    pos.location = (-980, -140)
    px, py, _ = gn_sep_xyz(ng, pos.outputs["Position"], loc=(-780, -140))

    cr_info = ng.nodes.new("GeometryNodeObjectInfo")
    cr_info.transform_space = "ORIGINAL"
    cr_info.inputs["Object"].default_value = crawler_root
    cr_info.location = (-980, -340)
    cx, _, _ = gn_sep_xyz(ng, cr_info.outputs["Location"], loc=(-780, -340))

    # Harvest mask: inside collector width (|Y| < 1.28 m) AND behind collector mouth (px > cx - 2.54 m)
    dx = gn_math(ng, "SUBTRACT", px, cx, loc=(-560, -260))
    abs_y = gn_math(ng, "ABSOLUTE", py, loc=(-560, -120))
    in_lane = gn_map_range(ng, abs_y, 1.20, 1.34, 1.0, 0.0, loc=(-360, -120))
    swept_x = gn_map_range(ng, dx, -2.62, -2.34, 0.0, 1.0, loc=(-360, -300))
    harvested = gn_math(ng, "MULTIPLY", in_lane, swept_x, loc=(-140, -200))
    keep_scale = gn_math(ng, "SUBTRACT", 1.0, harvested, clamp=True, loc=(60, -200))

    # Random natural size variation (0.75 .. 1.65) * keep_scale
    rnd_s = ng.nodes.new("FunctionNodeRandomValue")
    rnd_s.data_type = "FLOAT"
    rnd_s.inputs["Min"].default_value = 0.75
    rnd_s.inputs["Max"].default_value = 1.68
    rnd_s.inputs["Seed"].default_value = 109
    rnd_s.location = (-140, -420)

    final_s_val = gn_math(ng, "MULTIPLY", rnd_s.outputs["Value"], keep_scale, loc=(240, -300))
    scale_vec = gn_comb_xyz(ng, final_s_val, final_s_val, final_s_val, loc=(420, -300))

    # Random Z yaw rotation for organic scatter
    rnd_rot = ng.nodes.new("FunctionNodeRandomValue")
    rnd_rot.data_type = "FLOAT_VECTOR"
    rnd_rot.inputs["Min"].default_value = (-0.18, -0.18, 0.0)
    rnd_rot.inputs["Max"].default_value = (0.18, 0.18, 6.28318)
    rnd_rot.inputs["Seed"].default_value = 211
    rnd_rot.location = (200, -520)

    # Sink slightly (-0.012 m) so nodules sit half-embedded in pelagic ooze
    sink = ng.nodes.new("GeometryNodeSetPosition")
    sink.inputs["Offset"].default_value = (0.0, 0.0, -0.010)
    sink.location = (-40, 200)
    ng.links.new(dist.outputs["Points"], sink.inputs["Geometry"])

    col_info = ng.nodes.new("GeometryNodeCollectionInfo")
    col_info.inputs["Collection"].default_value = proto_col
    col_info.inputs["Separate Children"].default_value = True
    col_info.inputs["Reset Children"].default_value = True
    col_info.location = (220, 40)

    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    inst.inputs["Pick Instance"].default_value = True
    inst.location = (620, 140)
    ng.links.new(sink.outputs["Geometry"], inst.inputs["Points"])
    ng.links.new(col_info.outputs["Instances"], inst.inputs["Instance"])
    ng.links.new(rnd_rot.outputs["Value"], inst.inputs["Rotation"])
    ng.links.new(scale_vec, inst.inputs["Scale"])

    ng.links.new(inst.outputs["Instances"], n_out.inputs["Geometry"])

    mod = field_obj.modifiers.new(name="PolymetallicNoduleField", type="NODES")
    mod.node_group = ng
    return field_obj


def _build_abyssal_glass_sponges(env_col, mat_sponge, mat_nodule):
    """
    Place delicate abyssal stalked glass sponges (Hyalonema) and rock outcrops outside the mining lane
    (|Y| = 2.0 .. 5.8 m) so viewers see fragile benthic fauna preserved cleanly beside the mitigated track.
    """
    random.seed(909)
    spots = [
        (5.4, 2.95), (3.6, -3.45), (1.8, 3.05), (0.2, -2.95),
        (-1.5, 2.85), (-3.1, -3.15), (-4.8, 2.75), (-6.4, -2.95),
        (-7.9, 3.15), (4.1, 4.10), (-0.8, -4.15), (-5.5, 3.95),
    ]
    for idx, (sx, sy) in enumerate(spots):
        sz = terrain_base_z(sx, sy)
        h = random.uniform(0.32, 0.58)
        lean_x = random.uniform(-0.10, 0.10)
        lean_y = random.uniform(-0.10, 0.10)

        # Anchor basalt/manganese pebble at base
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.075, location=(sx, sy, sz + 0.02))
        base = bpy.context.active_object
        base.name = f"BenthicAnchor_{idx:02d}"
        base.scale = (1.3, 1.1, 0.55)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        smooth_shade(base)
        base.data.materials.append(mat_nodule)
        move_to_collection(base, env_col)

        # Slender silica stalk
        stalk_pts = [
            (sx, sy, sz + 0.02),
            (sx + lean_x * 0.4, sy + lean_y * 0.4, sz + h * 0.52),
            (sx + lean_x, sy + lean_y, sz + h),
        ]
        tube_path(
            f"GlassSponge_Stalk_{idx:02d}",
            stalk_pts,
            radius=0.009,
            mat=mat_sponge,
            res=6,
            col=env_col,
        )
        # Open fluted Euplectella-style abyssal glass sponge lattice chalice + delicate crown tendrils
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24,
            radius=random.uniform(0.042, 0.062),
            depth=random.uniform(0.16, 0.23),
            end_fill_type="NOTHING",
            location=(sx + lean_x, sy + lean_y, sz + h + 0.08),
            rotation=(lean_y * 0.5, -lean_x * 0.5, 0.0),
        )
        calyx = bpy.context.active_object
        calyx.name = f"GlassSponge_Chalice_{idx:02d}"
        # Flare upper rim & flute ribs organically like a real deep-sea Venus' flower basket sponge
        for v in calyx.data.vertices:
            ang = math.atan2(v.co.y, v.co.x)
            ht = (v.co.z + 0.10) / 0.20
            flare = 0.45 + 0.85 * max(0.0, ht)
            flute = 1.0 + 0.12 * math.sin(ang * 8.0 + ht * 4.0)
            v.co.x *= flare * flute
            v.co.y *= flare * flute
        calyx.data.update()
        sol = calyx.modifiers.new(name="Wall", type="SOLIDIFY")
        sol.thickness = 0.005
        bpy.ops.object.modifier_apply(modifier=sol.name)
        smooth_shade(calyx)
        calyx.data.materials.append(mat_sponge)
        move_to_collection(calyx, env_col)


def _build_water_domain_and_marine_snow(env_col, proto_col, mats):
    """
    1. Bounded Volumetric Abyssal Water Domain (54 m × 40 m × 16 m) for volumetric spotlight cones
    2. 4,500 Geometry-Nodes-instanced drifting Marine Snow flakes for underwater parallax & bokeh
    """
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 6.8))
    water_box = bpy.context.active_object
    water_box.name = "Abyssal_Water_VolumeDomain"
    water_box.scale = (54.0, 40.0, 16.5)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    water_box.display_type = "WIRE"
    water_box.data.materials.append(mats["water_volume"])
    move_to_collection(water_box, env_col)

    # Marine snow mote prototype
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0075, location=(0, 0, 0))
    mote_proto = bpy.context.active_object
    mote_proto.name = "Proto_MarineSnowMote"
    mote_proto.scale = (1.35, 0.95, 0.65)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    smooth_shade(mote_proto)
    mote_proto.data.materials.append(mats["marine_snow"])
    move_to_collection(mote_proto, proto_col)

    snow_mesh = bpy.data.meshes.new("MarineSnow_Carrier")
    snow_obj = bpy.data.objects.new("Abyssal_Marine_Snow", snow_mesh)
    env_col.objects.link(snow_obj)

    ng = bpy.data.node_groups.new("GN_MarineSnow", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_in = ng.nodes.new("NodeGroupInput")
    n_out = ng.nodes.new("NodeGroupOutput")
    n_out.location = (860, 0)

    pts = ng.nodes.new("GeometryNodePoints")
    pts.inputs["Count"].default_value = 4200
    pts.location = (-680, 140)

    rnd_pos = ng.nodes.new("FunctionNodeRandomValue")
    rnd_pos.data_type = "FLOAT_VECTOR"
    rnd_pos.inputs["Min"].default_value = (-15.0, -10.5, 0.12)
    rnd_pos.inputs["Max"].default_value = (13.0, 10.5, 6.2)
    rnd_pos.inputs["Seed"].default_value = 515
    rnd_pos.location = (-680, -80)

    time_n = ng.nodes.new("GeometryNodeInputSceneTime")
    time_n.location = (-680, -320)

    # Gentle abyssal bottom-current drift + slow marine snow settling
    dx_t = gn_math(ng, "MULTIPLY", time_n.outputs["Seconds"], 0.065, loc=(-450, -280))
    dy_t = gn_math(ng, "MULTIPLY", time_n.outputs["Seconds"], -0.028, loc=(-450, -400))
    dz_t = gn_math(ng, "MULTIPLY", time_n.outputs["Seconds"], -0.032, loc=(-450, -520))
    drift_vec = gn_comb_xyz(ng, dx_t, dy_t, dz_t, loc=(-240, -380))

    noise = ng.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.45
    noise.location = (-450, -80)
    ng.links.new(rnd_pos.outputs["Value"], noise.inputs["Vector"])

    n_centered = ng.nodes.new("ShaderNodeVectorMath")
    n_centered.operation = "ADD"
    n_centered.inputs[1].default_value = (-0.5, -0.5, -0.5)
    n_centered.location = (-240, -80)
    ng.links.new(noise.outputs["Color"], n_centered.inputs[0])

    n_amp = ng.nodes.new("ShaderNodeVectorMath")
    n_amp.operation = "SCALE"
    n_amp.inputs["Scale"].default_value = 0.45
    n_amp.location = (-50, -80)
    ng.links.new(n_centered.outputs["Vector"], n_amp.inputs[0])

    p_sum1 = ng.nodes.new("ShaderNodeVectorMath")
    p_sum1.operation = "ADD"
    p_sum1.location = (140, -40)
    ng.links.new(rnd_pos.outputs["Value"], p_sum1.inputs[0])
    ng.links.new(drift_vec, p_sum1.inputs[1])

    p_sum2 = ng.nodes.new("ShaderNodeVectorMath")
    p_sum2.operation = "ADD"
    p_sum2.location = (310, 0)
    ng.links.new(p_sum1.outputs["Vector"], p_sum2.inputs[0])
    ng.links.new(n_amp.outputs["Vector"], p_sum2.inputs[1])

    ng.links.new(p_sum2.outputs["Vector"], pts.inputs["Position"])

    mote_info = ng.nodes.new("GeometryNodeObjectInfo")
    mote_info.inputs["Object"].default_value = mote_proto
    mote_info.location = (310, -240)

    rnd_sc = ng.nodes.new("FunctionNodeRandomValue")
    rnd_sc.data_type = "FLOAT"
    rnd_sc.inputs["Min"].default_value = 0.45
    rnd_sc.inputs["Max"].default_value = 1.85
    rnd_sc.inputs["Seed"].default_value = 888
    rnd_sc.location = (310, -440)
    sc_vec = gn_comb_xyz(ng, rnd_sc.outputs["Value"], rnd_sc.outputs["Value"], rnd_sc.outputs["Value"], loc=(490, -440))

    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    inst.location = (650, 80)
    ng.links.new(pts.outputs["Points"], inst.inputs["Points"])
    ng.links.new(mote_info.outputs["Geometry"], inst.inputs["Instance"])
    ng.links.new(sc_vec, inst.inputs["Scale"])
    ng.links.new(inst.outputs["Instances"], n_out.inputs["Geometry"])

    mod = snow_obj.modifiers.new(name="AbyssalMarineSnow", type="NODES")
    mod.node_group = ng


def build_abyssal_environment(crawler_root, mats: dict) -> dict:
    """Build complete deep-sea 4,200 m polymetallic nodule environment."""
    env_col = get_or_create_collection("01_Abyssal_Environment")
    proto_col = get_or_create_collection("99_Hidden_Prototypes", hide_render=True)

    seabed = _build_seabed_mesh(env_col, mats["seabed"])
    _attach_dynamic_track_ruts_gn(seabed, crawler_root)

    nodule_proto_col = get_or_create_collection("99a_Nodule_Protos", parent=proto_col, hide_render=True)
    _build_nodule_prototypes(nodule_proto_col, mats["nodule"])
    nodule_field = _attach_nodule_field_gn(seabed, env_col, nodule_proto_col, crawler_root)

    # Seabed glass sponge stalks removed per user request for a cleaner realistic nodule plain.
    _build_water_domain_and_marine_snow(env_col, proto_col, mats)

    return {
        "collection": env_col,
        "proto_collection": proto_col,
        "seabed": seabed,
        "nodule_field": nodule_field,
    }
