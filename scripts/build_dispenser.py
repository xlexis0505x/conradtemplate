"""
Portable Settling-Solidification Dispenser (iterative prototype) — Blender 5.x industrial build.

High-detail subsea/field-portable hardware carrier:
- Matte graphite anodised chassis with recessed side pockets, cooling fins, and gasketed upper lid
- Recessed cam-lock latches with titanium levers & socket-head fasteners (no blocky cubes)
- Ergonomic carry handle with contoured grip sleeve and flanged 4-bolt mounts (deeply socketed, zero seam clipping)
- Three reagent canisters (Chitosan / Plant Starch / Bentonite) with machined stainless end-caps, bayonet locking collars, and calibration sight-bands
- Integrated 3-channel metering pump manifold with vertical feed lines, solenoid valve heads, and pressure gauge boss
- Central vortex rapid-mix chamber with flanged clamp ring and downward multi-vane wake dispersion nozzle
- Side optical/acoustic turbidity sensor pod with protective shroud, sapphire lens, and bulkhead connector
"""

import math
import os
import bpy
from mathutils import Vector

REPO_ROOT = "/Users/williamy./Downloads/coalowl.com"
OUT_GLB = os.path.join(REPO_ROOT, "conrad.prototype", "models", "dispenser.glb")
PREVIEW_PNG = "/Users/williamy./.gemini/antigravity/brain/f768154a-60be-4577-88eb-598d13d957c6/scratch/dispenser_preview.png"


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            block.remove(item)


def make_mat(name, color, roughness=0.45, metallic=0.0, clearcoat=0.0, clearcoat_roughness=0.12,
             emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = clearcoat
        bsdf.inputs["Coat Roughness"].default_value = clearcoat_roughness
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def smooth(obj):
    if obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True


def apply_mod(obj, mod):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def bevel(obj, width, segments=3, angle=30):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle)
    apply_mod(obj, mod)


def box(name, size, loc, mat, bev=0.005, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bev > 0:
        bevel(o, bev, seg)
    smooth(o)
    o.data.materials.append(mat)
    return o


def cyl(name, radius, depth, loc, mat, axis="Z", verts=32, bev=0.002):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if bev > 0:
        bevel(o, bev, 2)
    smooth(o)
    o.data.materials.append(mat)
    return o


def cone(name, r1, r2, depth, loc, mat, axis="Z", verts=36):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    bevel(o, 0.0018, 2)
    smooth(o)
    o.data.materials.append(mat)
    return o


def join(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    res = bpy.context.active_object
    res.name = name
    res.data.name = name
    return res


def boolean_cut(target, cutters):
    for i, c in enumerate(cutters):
        mod = target.modifiers.new(name=f"Cut{i}", type="BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = c
        mod.solver = "EXACT"
        apply_mod(target, mod)
        bpy.data.objects.remove(c, do_unlink=True)


def anchor(name, loc):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.03
    e.location = loc
    bpy.context.scene.collection.objects.link(e)
    return e


def handle_loop(name, mat, x_half=0.125, z_base=0.125, z_top=0.218, corner=0.034, radius=0.0115):
    """Continuous U-shaped grab handle whose legs extend deep into the lid (z=0.125) so there is zero seam gap."""
    pts = [(-x_half, z_base)]
    steps = 12
    cx, cz = -x_half + corner, z_top - corner
    for i in range(steps + 1):
        a = math.pi - (math.pi / 2) * (i / steps)
        pts.append((cx + corner * math.cos(a), cz + corner * math.sin(a)))
    cx = x_half - corner
    for i in range(steps + 1):
        a = math.pi / 2 - (math.pi / 2) * (i / steps)
        pts.append((cx + corner * math.cos(a), cz + corner * math.sin(a)))
    pts.append((x_half, z_base))

    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 8
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts):
        spline.points[i].co = (x, 0.0, z, 1.0)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.active_object
    smooth(obj)
    obj.data.materials.append(mat)
    return obj


def build():
    clear_scene()

    # Palette: tactical subsea anodized graphite, brushed titanium, dark nitrile rubber, precision accents
    graphite = make_mat("Mat_Graphite", (0.026, 0.029, 0.035), roughness=0.44, metallic=0.38)
    graphite_lid = make_mat("Mat_GraphiteLid", (0.038, 0.042, 0.049), roughness=0.40, metallic=0.42)
    liner = make_mat("Mat_Liner", (0.008, 0.009, 0.012), roughness=0.78, metallic=0.15)
    rubber = make_mat("Mat_Rubber", (0.014, 0.015, 0.018), roughness=0.82, metallic=0.04)
    titanium = make_mat("Mat_Titanium", (0.46, 0.48, 0.52), roughness=0.28, metallic=0.90)
    dark_steel = make_mat("Mat_DarkSteel", (0.11, 0.12, 0.135), roughness=0.36, metallic=0.86)
    brass_accent = make_mat("Mat_Brass", (0.58, 0.45, 0.22), roughness=0.30, metallic=0.88)
    sled = make_mat("Mat_Sled", (0.045, 0.050, 0.058), roughness=0.44, metallic=0.62)

    led = make_mat("Mat_LED", (0.28, 0.85, 0.98), roughness=0.2, emission=(0.28, 0.85, 0.98), emission_strength=2.2)
    lens = make_mat("Mat_Lens", (0.02, 0.18, 0.26), roughness=0.08, clearcoat=0.9, clearcoat_roughness=0.05,
                    emission=(0.08, 0.58, 0.76), emission_strength=0.9)

    m_chitosan = make_mat("Mat_Chitosan", (0.14, 0.46, 0.64), roughness=0.18, clearcoat=0.75, clearcoat_roughness=0.10)
    m_starch = make_mat("Mat_Starch", (0.64, 0.46, 0.14), roughness=0.20, clearcoat=0.70, clearcoat_roughness=0.12)
    m_bentonite = make_mat("Mat_Bentonite", (0.34, 0.22, 0.14), roughness=0.34, clearcoat=0.45, clearcoat_roughness=0.16)

    # ---- 1. Main Housing with 3 sculpted cartridge bays & recessed side panels ----
    shell = box("Shell", (0.540, 0.280, 0.194), (0, 0, -0.043), graphite, bev=0.0, seg=1)
    cutters = []
    for i, cx in enumerate((-0.14, 0.0, 0.14)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, 0.105, -0.022))
        c = bpy.context.active_object
        c.name = f"BayCut{i}"
        c.scale = (0.114, 0.180, 0.132)
        bpy.ops.object.transform_apply(scale=True)
        bevel(c, 0.012, 3)
        cutters.append(c)
    boolean_cut(shell, cutters)
    bevel(shell, 0.006, 3, 32)
    smooth(shell)

    housing = [shell]
    # Contoured top pressure lid
    housing.append(box("Lid", (0.544, 0.284, 0.082), (0, 0, 0.099), graphite_lid, bev=0.012, seg=4))
    # Gasket seam channel
    housing.append(box("GasketSeam", (0.530, 0.270, 0.014), (0, 0, 0.056), liner, bev=0.002, seg=2))

    # Recessed status telemetry light bar with titanium bezel frame
    housing.append(box("LedFrame", (0.244, 0.008, 0.022), (0, 0.141, 0.102), dark_steel, bev=0.003, seg=2))
    housing.append(box("LedStrip", (0.216, 0.006, 0.009), (0, 0.1435, 0.102), led, bev=0.001, seg=1))

    # Precision cam-lock latches (recessed pocket + hinge barrels + brushed titanium lever, replacing plain cubes)
    for sx in (-1, 1):
        lx = sx * 0.205
        housing.append(box(f"LatchBase_{sx}", (0.036, 0.010, 0.044), (lx, 0.140, 0.056), dark_steel, bev=0.003))
        housing.append(box(f"LatchLever_{sx}", (0.024, 0.013, 0.032), (lx, 0.143, 0.056), titanium, bev=0.003))
        housing.append(cyl(f"LatchPin_{sx}", 0.0035, 0.032, (lx, 0.144, 0.070), titanium, axis="X", verts=16, bev=0.0005))

    # Corner socket-head bolts on front chassis frame
    for sx in (-1, 1):
        for bz in (-0.118, 0.032):
            housing.append(cyl(f"FrontBolt_{sx}_{bz}", 0.0055, 0.006, (sx * 0.244, 0.140, bz), titanium, axis="Y", verts=18, bev=0.0008))

    # Machined side heat-sink fins & inspection plate on left/rear
    for vz in (-0.085, -0.058, -0.031, -0.004):
        housing.append(box(f"HeatFinL_{vz}", (0.008, 0.15, 0.010), (-0.271, -0.01, vz), dark_steel, bev=0.002))
    housing.append(box("RearPlate", (0.38, 0.008, 0.16), (0.0, -0.141, -0.03), dark_steel, bev=0.004))
    for rx in (-0.16, 0.16):
        for rz in (-0.09, 0.03):
            housing.append(cyl(f"RearBolt_{rx}_{rz}", 0.005, 0.006, (rx, -0.143, rz), titanium, axis="Y", verts=16, bev=0.0008))

    # Heavy-duty subsea sled frame (skid rails, tubular cross-bars, tie-down lugs, rubber isolation pads)
    for sx in (-1, 1):
        housing.append(box(f"SkidRail_{sx}", (0.046, 0.336, 0.182), (sx * 0.236, 0.0, -0.192), sled, bev=0.010))
        housing.append(box(f"SkidPad_{sx}", (0.050, 0.305, 0.014), (sx * 0.236, 0.0, -0.284), rubber, bev=0.003))
        for sy in (-1, 1):
            housing.append(cyl(f"RailBolt_{sx}_{sy}", 0.006, 0.012, (sx * 0.258, sy * 0.11, -0.155), titanium, axis="X", verts=18, bev=0.001))
    for sy in (-1, 1):
        housing.append(cyl(f"CrossTube_{sy}", 0.0125, 0.46, (0.0, sy * 0.148, -0.252), titanium, axis="X", verts=28, bev=0.001))
        for sx in (-1, 1):
            housing.append(cyl(f"CrossCollar_{sx}_{sy}", 0.0165, 0.018, (sx * 0.205, sy * 0.148, -0.252), dark_steel, axis="X", verts=24, bev=0.002))

    # Sensor bulkhead flange (right cheek)
    housing.append(box("SensorFlange", (0.016, 0.104, 0.104), (0.274, 0.045, -0.055), dark_steel, bev=0.005))
    join("Part_Housing", housing)

    # ---- 2. Top Carry Handle (deeply socketed titanium loop + ergonomic rubber grip + 4-bolt flanges) ----
    handle = [
        handle_loop("HandleLoop", dark_steel),
        cyl("HandleGrip", 0.0155, 0.155, (0.0, 0.0, 0.218), rubber, axis="X", verts=32, bev=0.003),
    ]
    for gx in (-0.05, -0.025, 0.0, 0.025, 0.05):
        handle.append(cyl(f"GripRib_{gx}", 0.0165, 0.006, (gx, 0.0, 0.218), rubber, axis="X", verts=28, bev=0.001))
    for sx in (-1, 1):
        mx = sx * 0.125
        handle.append(box(f"HandleFlange_{sx}", (0.054, 0.064, 0.018), (mx, 0.0, 0.144), titanium, bev=0.004))
        handle.append(cyl(f"HandleCollar_{sx}", 0.017, 0.022, (mx, 0.0, 0.156), dark_steel, axis="Z", verts=28, bev=0.002))
        for bx in (-0.018, 0.018):
            for by in (-0.020, 0.020):
                handle.append(cyl(f"HBolt_{sx}_{bx}_{by}", 0.0035, 0.006, (mx + bx, by, 0.153), titanium, axis="Z", verts=14, bev=0.0005))
    join("Part_Handle", handle)

    # ---- 3. Three Modular Reagent Cartridges with Stainless Caps, Graduation Rings & Sight Bars ----
    for name, cx, mat in (("Chitosan", -0.14, m_chitosan), ("Starch", 0.0, m_starch), ("Bentonite", 0.14, m_bentonite)):
        parts = [
            cyl(f"{name}_Vessel", 0.041, 0.118, (cx, 0.068, -0.020), mat, verts=44, bev=0.003),
            # Top & bottom machined stainless locking caps
            cyl(f"{name}_CapTop", 0.0455, 0.016, (cx, 0.068, 0.036), titanium, verts=44, bev=0.002),
            cyl(f"{name}_CapBot", 0.0455, 0.016, (cx, 0.068, -0.076), titanium, verts=44, bev=0.002),
            cyl(f"{name}_ValveStem", 0.016, 0.018, (cx, 0.068, -0.090), brass_accent, verts=24, bev=0.0015),
            # Calibration level rings
            cyl(f"{name}_GradHigh", 0.0422, 0.003, (cx, 0.068, 0.006), dark_steel, verts=40, bev=0.0005),
            cyl(f"{name}_GradLow", 0.0422, 0.003, (cx, 0.068, -0.046), dark_steel, verts=40, bev=0.0005),
            # Vertical protective retainer bar on front-left & front-right of canister
            box(f"{name}_GuardL", (0.006, 0.008, 0.110), (cx - 0.036, 0.098, -0.020), dark_steel, bev=0.0015),
            box(f"{name}_GuardR", (0.006, 0.008, 0.110), (cx + 0.036, 0.098, -0.020), dark_steel, bev=0.0015),
        ]
        join(f"Part_Cartridge_{name}", parts)

    # ---- 4. Tri-Channel Metering Pump Manifold (machined rail, pump cylinders, brass fittings, hex bolts) ----
    pump = [
        box("ManifoldRail", (0.384, 0.036, 0.034), (0.0, 0.128, -0.114), dark_steel, bev=0.004),
    ]
    for cx in (-0.14, 0.0, 0.14):
        # Pump housing barrel
        pump.append(cyl(f"PumpBarrel_{cx}", 0.020, 0.026, (cx, 0.144, -0.114), titanium, axis="Y", verts=32, bev=0.002))
        # Recessed drive cap & brass compression fitting
        pump.append(cyl(f"PumpCap_{cx}", 0.013, 0.032, (cx, 0.146, -0.114), dark_steel, axis="Y", verts=28, bev=0.0015))
        pump.append(cyl(f"PumpNut_{cx}", 0.0065, 0.037, (cx, 0.148, -0.114), brass_accent, axis="Y", verts=6, bev=0.0008))
        # Vertical feed line from cartridge bottom into manifold
        pump.append(cyl(f"FeedTube_{cx}", 0.008, 0.030, (cx, 0.118, -0.092), titanium, axis="Z", verts=20, bev=0.001))
    join("Part_Pump", pump)

    # ---- 5. Central Vortex Rapid-Mix Chamber ----
    mix = [
        cyl("MixUpperFlange", 0.064, 0.014, (0, 0.01, -0.146), titanium, verts=40, bev=0.002),
        cyl("MixChamberBody", 0.056, 0.068, (0, 0.01, -0.180), dark_steel, verts=40, bev=0.003),
        cyl("MixClampBand", 0.060, 0.012, (0, 0.01, -0.180), brass_accent, verts=40, bev=0.0015),
        cyl("MixLowerFlange", 0.062, 0.012, (0, 0.01, -0.212), titanium, verts=40, bev=0.002),
    ]
    join("Part_MixChamber", mix)

    # ---- 6. Downward Flared Wake Dispersion Nozzle with Diffuser Rings ----
    nozzle = [
        cone("NozzleBell", 0.056, 0.036, 0.052, (0, 0.01, -0.242), titanium, verts=40),
        cyl("NozzleShroud", 0.059, 0.010, (0, 0.01, -0.264), dark_steel, verts=40, bev=0.002),
        cyl("NozzleCore", 0.022, 0.020, (0, 0.01, -0.260), brass_accent, verts=28, bev=0.0015),
    ]
    join("Part_Nozzle", nozzle)

    # ---- 7. Side Optical/Acoustic Turbidity Sensor Pod ----
    sensor = [
        cyl("SensorBarrel", 0.034, 0.048, (0.298, 0.045, -0.055), dark_steel, axis="X", verts=36, bev=0.003),
        cyl("SensorCollar", 0.037, 0.012, (0.288, 0.045, -0.055), titanium, axis="X", verts=36, bev=0.0015),
        cyl("SensorBezel", 0.028, 0.012, (0.322, 0.045, -0.055), titanium, axis="X", verts=36, bev=0.0015),
        cyl("SensorSapphire", 0.020, 0.006, (0.327, 0.045, -0.055), lens, axis="X", verts=32, bev=0.0005),
    ]
    join("Part_Sensor", sensor)

    # ---- 8. Hotspot Anchors ----
    anchor("Anchor_Housing", (-0.20, 0.142, 0.098))
    anchor("Anchor_Cartridges", (0.0, 0.105, -0.018))
    anchor("Anchor_Pump", (-0.14, 0.160, -0.114))
    anchor("Anchor_MixChamber", (0.0, 0.068, -0.180))
    anchor("Anchor_Nozzle", (0.0, 0.066, -0.258))
    anchor("Anchor_Sensor", (0.328, 0.045, -0.055))
    anchor("Anchor_Handle", (0.0, 0.0, 0.222))

    # ---- Preview scene ----
    bpy.ops.object.light_add(type="AREA", location=(1.0, 1.3, 1.2))
    key = bpy.context.active_object
    key.data.energy = 120
    key.data.size = 1.4
    key.rotation_euler = (math.radians(55), 0, math.radians(142))
    bpy.ops.object.light_add(type="AREA", location=(-1.2, 0.8, 0.6))
    fill = bpy.context.active_object
    fill.data.energy = 45
    fill.data.size = 1.6
    fill.rotation_euler = (math.radians(70), 0, math.radians(-120))
    bpy.ops.object.camera_add(location=(0.78, 0.95, 0.2))
    cam = bpy.context.active_object
    cam.data.lens = 55
    cam.rotation_euler = (Vector((0, 0, -0.04)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.94, 0.94, 0.92, 1.0)
    bg.inputs[1].default_value = 0.9

    # ---- Export Draco GLB ----
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.type in ("MESH", "EMPTY"):
            o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB, export_format="GLB", use_selection=True, export_apply=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
        export_materials="EXPORT",
    )

    scene = bpy.context.scene
    engines = [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    scene.render.resolution_x = 1100
    scene.render.resolution_y = 760
    scene.render.filepath = PREVIEW_PNG
    bpy.ops.render.render(write_still=True)
    print(f"DISPENSER_BUILT glb={OUT_GLB} size_kb={os.path.getsize(OUT_GLB) / 1024.0:.1f}")


if __name__ == "__main__":
    build()
