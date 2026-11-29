"""
Deep-Sea Mining Crawler with Rear-Mounted Settling-Solidification Dosing Module — Blender 5.x build.

Clean, realistic industrial subsea aesthetic matching the Portable Dispenser:
- Twin heavy-duty tracked undercarriage (caterpillar belts, molded grouser cleats, drive sprockets, bogie wheels, titanium cross-axles)
- Sculpted graphite/slate syntactic buoyancy hull with chamfered panels, hydraulic front polymetallic-nodule collector scoop, and dual subsea LED worklights
- Slurry/exhaust riser conduit routing disturbed discharge to the rear wake
- Rear-mounted DRUNKEAST/POSEIDON Ternary Bio-Composite Dosing Module bolted onto the crawler tail:
    * Armored pressure housing & telemetry LED strip
    * Three pressurised reagent tanks (Chitosan / Plant Starch / Bentonite)
    * Tri-channel high-pressure dosing manifold
    * Wide-span 5-port benthic wake diffuser bar positioned over the rear sediment plume
    * Side-mounted 75 kHz / 300 kHz Dual ADCP & optical turbidity array
    * Top ROV recovery lift bail & wet-mate umbilical junction
"""

import math
import os
import bpy
from mathutils import Vector

REPO_ROOT = "/Users/williamy./Downloads/coalowl.com"
OUT_GLB = os.path.join(REPO_ROOT, "conrad.prototype", "models", "crawler-dispenser.glb")
PREVIEW_PNG = "/Users/williamy./.gemini/antigravity/brain/85cd014d-c4e8-434d-8e4b-56aa50f7ccbf/scratch/crawler_dispenser_preview.png"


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


def box(name, size, loc, mat, bev=0.005, seg=3, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bev > 0:
        bevel(o, bev, seg)
    smooth(o)
    o.data.materials.append(mat)
    return o


def cyl(name, radius, depth, loc, mat, axis="Z", verts=32, bev=0.002, rot_override=None):
    if rot_override is not None:
        rot = rot_override
    else:
        rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if bev > 0:
        bevel(o, bev, 2)
    smooth(o)
    o.data.materials.append(mat)
    return o


def cone(name, r1, r2, depth, loc, mat, axis="Z", verts=32):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    bevel(o, 0.0014, 2)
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


def anchor(name, loc):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.03
    e.location = loc
    bpy.context.scene.collection.objects.link(e)
    return e


def tube_path(name, pts, radius, mat, res=8):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = res
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        spline.points[i].co = (p[0], p[1], p[2], 1.0)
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

    # Exact same studio-calibrated industrial PBR material palette as the handheld dispenser
    graphite = make_mat("Mat_Graphite", (0.026, 0.029, 0.035), roughness=0.44, metallic=0.38)
    graphite_lid = make_mat("Mat_GraphiteLid", (0.042, 0.047, 0.056), roughness=0.40, metallic=0.42)
    buoyancy = make_mat("Mat_Buoyancy", (0.068, 0.076, 0.088), roughness=0.46, metallic=0.22)
    liner = make_mat("Mat_Liner", (0.008, 0.009, 0.012), roughness=0.78, metallic=0.15)
    rubber = make_mat("Mat_Rubber", (0.014, 0.015, 0.018), roughness=0.84, metallic=0.04)
    titanium = make_mat("Mat_Titanium", (0.46, 0.48, 0.52), roughness=0.28, metallic=0.90)
    dark_steel = make_mat("Mat_DarkSteel", (0.11, 0.12, 0.135), roughness=0.36, metallic=0.86)
    brass_accent = make_mat("Mat_Brass", (0.58, 0.45, 0.22), roughness=0.30, metallic=0.88)
    sled = make_mat("Mat_Sled", (0.045, 0.050, 0.058), roughness=0.44, metallic=0.62)

    led = make_mat("Mat_LED", (0.28, 0.85, 0.98), roughness=0.2, emission=(0.28, 0.85, 0.98), emission_strength=2.2)
    headlight = make_mat("Mat_Headlight", (0.85, 0.95, 1.0), roughness=0.12, emission=(0.82, 0.94, 1.0), emission_strength=2.6)
    lens = make_mat("Mat_Lens", (0.02, 0.18, 0.26), roughness=0.08, clearcoat=0.9, clearcoat_roughness=0.05,
                    emission=(0.08, 0.58, 0.76), emission_strength=0.9)

    m_chitosan = make_mat("Mat_Chitosan", (0.14, 0.46, 0.64), roughness=0.18, clearcoat=0.75, clearcoat_roughness=0.10)
    m_starch = make_mat("Mat_Starch", (0.64, 0.46, 0.14), roughness=0.20, clearcoat=0.70, clearcoat_roughness=0.12)
    m_bentonite = make_mat("Mat_Bentonite", (0.34, 0.22, 0.14), roughness=0.34, clearcoat=0.45, clearcoat_roughness=0.16)

    # =========================================================================
    # 1. DEEP-SEA MINING CRAWLER BASE (Front = -X, Rear = +X, Ground = -0.290)
    # =========================================================================
    crawler = []

    # ---- Twin Caterpillar Track Pods (y = ±0.195, x = -0.34 .. +0.26, z_min = -0.290) ----
    track_z_center = -0.212
    track_radius = 0.072
    track_x_front = -0.275
    track_x_rear = 0.215
    track_len = track_x_rear - track_x_front  # 0.490

    for sy in (-1, 1):
        ty = sy * 0.195
        # Continuous rubber belt (upper + lower runs + front & rear curved drums)
        crawler.append(box(f"TrackBeltTop_{sy}", (track_len, 0.092, 0.018),
                           ((track_x_front + track_x_rear) * 0.5, ty, track_z_center + track_radius - 0.004),
                           rubber, bev=0.003, seg=2))
        crawler.append(box(f"TrackBeltBot_{sy}", (track_len, 0.092, 0.018),
                           ((track_x_front + track_x_rear) * 0.5, ty, track_z_center - track_radius + 0.004),
                           rubber, bev=0.003, seg=2))
        # Front sprocket & rear idler drum wrapped in rubber tire band
        for tag, tx in (("F", track_x_front), ("R", track_x_rear)):
            crawler.append(cyl(f"TrackDrum_{sy}_{tag}", track_radius, 0.092, (tx, ty, track_z_center), rubber, axis="Y", verts=32, bev=0.003))
            crawler.append(cyl(f"TrackHub_{sy}_{tag}", 0.048, 0.098, (tx, ty, track_z_center), dark_steel, axis="Y", verts=24, bev=0.002))
            crawler.append(cyl(f"TrackCap_{sy}_{tag}", 0.022, 0.106, (tx, ty, track_z_center), titanium, axis="Y", verts=18, bev=0.0015))

        # Molded seabed grouser cleats along top & bottom track runs
        for i in range(11):
            gx = track_x_front + 0.02 + i * ((track_len - 0.04) / 10.0)
            crawler.append(box(f"CleatBot_{sy}_{i}", (0.014, 0.096, 0.008), (gx, ty, -0.286), rubber, bev=0.0015, seg=1))
            crawler.append(box(f"CleatTop_{sy}_{i}", (0.014, 0.096, 0.008), (gx, ty, track_z_center + track_radius + 0.007), rubber, bev=0.0015, seg=1))
        # Curved end cleats on front/rear drums
        for tag, tx, start_a in (("F", track_x_front, math.pi * 0.65), ("R", track_x_rear, -math.pi * 0.35)):
            for j in range(4):
                a = start_a + j * (math.pi * 0.7 / 3.0)
                cx = tx + (track_radius + 0.004) * math.cos(a)
                cz = track_z_center + (track_radius + 0.004) * math.sin(a)
                crawler.append(box(f"CleatArc_{sy}_{tag}_{j}", (0.010, 0.096, 0.012), (cx, ty, cz),
                                   rubber, bev=0.001, seg=1, rot=(0, -a, 0)))

        # Armored steel side track frame & 4 lower road bogie wheels
        crawler.append(box(f"TrackFrame_{sy}", (track_len + 0.02, 0.070, 0.068),
                           ((track_x_front + track_x_rear) * 0.5, ty, track_z_center), sled, bev=0.006))
        crawler.append(box(f"TrackGuard_{sy}", (track_len + 0.04, 0.102, 0.016),
                           ((track_x_front + track_x_rear) * 0.5, ty, -0.118), dark_steel, bev=0.004))
        for bx in (-0.18, -0.08, 0.02, 0.12):
            crawler.append(cyl(f"BogieWheel_{sy}_{bx}", 0.032, 0.098, (bx, ty, -0.244), dark_steel, axis="Y", verts=20, bev=0.0015))
            crawler.append(cyl(f"BogiePin_{sy}_{bx}", 0.011, 0.104, (bx, ty, -0.244), titanium, axis="Y", verts=14, bev=0.001))

    # Heavy tubular titanium cross-axles & lower chassis belly pan
    for ax in (-0.21, -0.02, 0.16):
        crawler.append(cyl(f"CrossAxle_{ax}", 0.020, 0.38, (ax, 0.0, -0.195), titanium, axis="Y", verts=24, bev=0.002))
    crawler.append(box("BellyFrame", (0.56, 0.27, 0.055), (-0.02, 0.0, -0.150), sled, bev=0.008))

    # ---- Main Crawler Hull & Sculpted Syntactic Buoyancy Body (x = -0.30 .. +0.12) ----
    crawler.append(box("CrawlerCoreHull", (0.44, 0.28, 0.135), (-0.08, 0.0, -0.055), graphite, bev=0.012, seg=3))
    # Upper syntactic buoyancy foam block (slightly inset, sleek chamfered ROV/crawler profile)
    crawler.append(box("BuoyancyMain", (0.40, 0.265, 0.110), (-0.09, 0.0, 0.058), buoyancy, bev=0.018, seg=4))
    crawler.append(box("BuoyancyNoseCap", (0.10, 0.245, 0.082), (-0.30, 0.0, 0.032), buoyancy, bev=0.016, seg=3, rot=(0, 0.28, 0)))
    # Side bumper rails & recessed side vents on crawler body
    for sy in (-1, 1):
        crawler.append(box(f"HullBumper_{sy}", (0.38, 0.014, 0.024), (-0.09, sy * 0.142, 0.010), dark_steel, bev=0.004))
        for vx in (-0.20, -0.14, -0.08, -0.02):
            crawler.append(box(f"HullRib_{sy}_{vx}", (0.010, 0.010, 0.068), (vx, sy * 0.141, -0.055), dark_steel, bev=0.002))
        # Top titanium equipment rails along buoyancy deck
        crawler.append(cyl(f"DeckRail_{sy}", 0.007, 0.34, (-0.09, sy * 0.112, 0.126), titanium, axis="X", verts=16, bev=0.001))
        for rx in (-0.23, 0.05):
            crawler.append(cyl(f"DeckPost_{sy}_{rx}", 0.008, 0.022, (rx, sy * 0.112, 0.116), dark_steel, axis="Z", verts=14, bev=0.001))

    # ---- Front Polymetallic Nodule Collector Head (x = -0.34 .. -0.46) ----
    # Angled collector hood + intake mouth hovering just above seabed
    crawler.append(box("CollectorHood", (0.145, 0.340, 0.095), (-0.395, 0.0, -0.175), graphite_lid, bev=0.010, seg=3, rot=(0, 0.26, 0)))
    crawler.append(box("CollectorLip", (0.045, 0.352, 0.020), (-0.455, 0.0, -0.228), titanium, bev=0.004, seg=2, rot=(0, 0.14, 0)))
    crawler.append(box("CollectorCavity", (0.065, 0.310, 0.055), (-0.425, 0.0, -0.208), liner, bev=0.003, seg=2, rot=(0, 0.22, 0)))
    # Side collector cheek plates
    for sy in (-1, 1):
        crawler.append(box(f"CollectorSide_{sy}", (0.160, 0.016, 0.115), (-0.395, sy * 0.172, -0.188), dark_steel, bev=0.004))
    # 5 intake nodule separator tines across front mouth
    for ty in (-0.11, -0.055, 0.0, 0.055, 0.11):
        crawler.append(box(f"IntakeTine_{ty}", (0.065, 0.008, 0.042), (-0.445, ty, -0.206), titanium, bev=0.0015))

    # Twin hydraulic lift arms connecting hull to front collector hood
    for sy in (-1, 1):
        crawler.append(cyl(f"HydBarrel_{sy}", 0.016, 0.120, (-0.310, sy * 0.110, -0.088), dark_steel,
                           rot_override=(0, math.radians(52), 0), verts=20, bev=0.0015))
        crawler.append(cyl(f"HydPiston_{sy}", 0.009, 0.110, (-0.360, sy * 0.110, -0.128), titanium,
                           rot_override=(0, math.radians(52), 0), verts=18, bev=0.001))
        crawler.append(box(f"HydBracket_{sy}", (0.032, 0.028, 0.032), (-0.275, sy * 0.110, -0.062), titanium, bev=0.003))

    # Dual front subsea LED worklights on nose brow
    for sy in (-1, 1):
        crawler.append(cyl(f"LampBody_{sy}", 0.020, 0.032, (-0.345, sy * 0.082, 0.018), dark_steel, axis="X", verts=24, bev=0.002))
        crawler.append(cyl(f"LampBezel_{sy}", 0.022, 0.008, (-0.360, sy * 0.082, 0.018), titanium, axis="X", verts=24, bev=0.001))
        crawler.append(cyl(f"LampGlow_{sy}", 0.015, 0.005, (-0.362, sy * 0.082, 0.018), headlight, axis="X", verts=20, bev=0.0005))

    # Slurry riser suction pipe & exhaust transfer duct routing from front collector back to dosing module
    riser_pts = [
        (-0.36, 0.0, -0.13),
        (-0.31, 0.0, -0.02),
        (-0.24, 0.0, 0.135),
        (-0.08, 0.0, 0.155),
        (0.06, 0.0, 0.155),
    ]
    crawler.append(tube_path("SlurryRiserPipe", riser_pts, 0.026, titanium, res=10))
    crawler.append(cyl("RiserFlangeTop", 0.040, 0.016, (0.06, 0.0, 0.155), dark_steel, axis="X", verts=28, bev=0.002))
    crawler.append(cyl("RiserCollarMid", 0.033, 0.018, (-0.16, 0.0, 0.148), brass_accent, axis="X", verts=24, bev=0.0015))
    # Vertical nodule lift turret flange on top center deck
    crawler.append(cyl("RiserTurret", 0.044, 0.065, (-0.09, 0.0, 0.148), dark_steel, axis="Z", verts=28, bev=0.003))
    crawler.append(cyl("RiserTurretCap", 0.052, 0.014, (-0.09, 0.0, 0.182), titanium, axis="Z", verts=28, bev=0.002))

    # Rear structural mounting bulkhead where our dosing module bolts onto the crawler (+X end)
    crawler.append(box("RearMountPlate", (0.022, 0.300, 0.210), (0.145, 0.0, -0.015), dark_steel, bev=0.005))
    for sy in (-1, 1):
        crawler.append(box(f"RearBracketArm_{sy}", (0.210, 0.028, 0.036), (0.245, sy * 0.138, -0.118), sled, bev=0.005))

    join("Part_Chassis", crawler)

    # =========================================================================
    # 2. REAR-MOUNTED SETTLING-SOLIDIFICATION DOSING MODULE (x = +0.16 .. +0.43)
    # =========================================================================

    # ---- 2A. Rear Dosing Housing Frame (part of Part_Chassis? Keep separate or join to Part_Intake / Part_Umbilical) ----
    # Let's include the armored rear dosing cradle & LED status bar inside Part_Intake or Part_Chassis:
    # Actually let's put the armored rear dosing pod frame + telemetry LED bar in Part_Chassis?
    # Better: keep Part_Chassis as the Mining Crawler + Rear Dosing Mount so highlighting Chassis shows the crawler integration,
    # and make the 3 Reagent Tanks, Dosing Manifold, Wake Vortex Mixer, Benthic Diffuser Bar, Dual ADCP Array, and ROV Umbilical each crisp highlightable rear modules!

    # ---- 2B. Three Reagent Cartridges Mounted Across the Rear Deck (matching handheld design) ----
    for name, ty, mat in (("Chitosan", -0.100, m_chitosan), ("Starch", 0.0, m_starch), ("Bentonite", 0.100, m_bentonite)):
        t_parts = [
            cyl(f"{name}_Vessel", 0.038, 0.138, (0.258, ty, 0.020), mat, verts=44, bev=0.003),
            # Top & bottom machined titanium locking caps
            cyl(f"{name}_CapTop", 0.0422, 0.016, (0.258, ty, 0.086), titanium, verts=44, bev=0.002),
            cyl(f"{name}_CapBot", 0.0422, 0.016, (0.258, ty, -0.046), titanium, verts=44, bev=0.002),
            cyl(f"{name}_ValveStem", 0.015, 0.018, (0.258, ty, -0.060), brass_accent, verts=24, bev=0.0015),
            # Calibration level rings
            cyl(f"{name}_GradHigh", 0.0392, 0.003, (0.258, ty, 0.046), dark_steel, verts=40, bev=0.0005),
            cyl(f"{name}_GradLow", 0.0392, 0.003, (0.258, ty, -0.006), dark_steel, verts=40, bev=0.0005),
            # Vertical dark-steel protective retainer bars flanking each cartridge (no cross-strap)
            box(f"{name}_GuardL", (0.007, 0.006, 0.126), (0.288, ty - 0.034, 0.020), dark_steel, bev=0.0015),
            box(f"{name}_GuardR", (0.007, 0.006, 0.126), (0.288, ty + 0.034, 0.020), dark_steel, bev=0.0015),
        ]
        join(f"Part_Tank_{name}", t_parts)

    # ---- 2C. Rear Dosing Manifold & High-Pressure Tri-Channel Pumps (x = +0.325) ----
    pumps = [
        # Armored dosing manifold block spanning across the rear face below the 3 tanks
        box("RearManifoldBlock", (0.042, 0.305, 0.038), (0.298, 0.0, -0.082), dark_steel, bev=0.005),
        # Upper telemetry header cap above the 3 tanks with cyan status LED bar
        box("DosingTopCap", (0.145, 0.305, 0.034), (0.245, 0.0, 0.118), graphite_lid, bev=0.007, seg=3),
        box("DosingLedBezel", (0.008, 0.195, 0.016), (0.318, 0.0, 0.118), dark_steel, bev=0.002),
        box("DosingLedStrip", (0.005, 0.172, 0.007), (0.321, 0.0, 0.118), led, bev=0.001),
        # Side armor cheek frames enclosing the rear dosing pod
        box("DosingCheekL", (0.155, 0.018, 0.210), (0.245, 0.155, 0.015), graphite, bev=0.005),
        box("DosingCheekR", (0.155, 0.018, 0.210), (0.245, -0.155, 0.015), graphite, bev=0.005),
    ]
    for ty in (-0.100, 0.0, 0.100):
        pumps.append(cyl(f"PumpActuator_{ty}", 0.019, 0.028, (0.322, ty, -0.082), titanium, axis="X", verts=28, bev=0.002))
        pumps.append(cyl(f"PumpSolenoid_{ty}", 0.013, 0.034, (0.326, ty, -0.082), dark_steel, axis="X", verts=24, bev=0.0015))
        pumps.append(cyl(f"PumpBrassNut_{ty}", 0.007, 0.040, (0.330, ty, -0.082), brass_accent, axis="X", verts=6, bev=0.0008))
        pumps.append(cyl(f"FeedDrop_{ty}", 0.0075, 0.032, (0.278, ty, -0.064), titanium, axis="Z", verts=18, bev=0.001))
    join("Part_Pumps", pumps)

    # ---- 2D. Rear Wake Vortex Mixing Chamber (coupling crawler exhaust to diffuser bar) ----
    mixer = [
        cyl("MixUpperFlange", 0.056, 0.014, (0.275, 0.0, -0.112), titanium, verts=36, bev=0.002),
        cyl("MixBody", 0.048, 0.062, (0.275, 0.0, -0.146), dark_steel, verts=36, bev=0.0025),
        cyl("MixBrassCollar", 0.052, 0.012, (0.275, 0.0, -0.146), brass_accent, verts=36, bev=0.0015),
        cyl("MixLowerFlange", 0.054, 0.012, (0.275, 0.0, -0.176), titanium, verts=36, bev=0.002),
        # Exhaust duct connecting crawler rear bulkhead into vortex chamber
        cyl("ExhaustCoupler", 0.036, 0.125, (0.205, 0.0, -0.146), dark_steel, axis="X", verts=32, bev=0.0025),
        cyl("ExhaustFlange", 0.044, 0.012, (0.155, 0.0, -0.146), titanium, axis="X", verts=32, bev=0.002),
        # Rear outlet elbow feeding the wide-span diffuser bar
        cyl("DiffuserNeck", 0.024, 0.095, (0.330, 0.0, -0.172), titanium, axis="X", verts=24, bev=0.002),
    ]
    join("Part_Intake", mixer)

    # ---- 2E. Wide-Span 5-Port Benthic Wake Diffuser Bar (tail of crawler, x = +0.380) ----
    diffuser = [
        cyl("DiffuserBar", 0.018, 0.360, (0.382, 0.0, -0.172), titanium, axis="Y", verts=32, bev=0.002),
        cyl("DiffuserEndL", 0.021, 0.012, (0.382, 0.180, -0.172), dark_steel, axis="Y", verts=28, bev=0.0015),
        cyl("DiffuserEndR", 0.021, 0.012, (0.382, -0.180, -0.172), dark_steel, axis="Y", verts=28, bev=0.0015),
        box("DiffuserGuard", (0.048, 0.350, 0.010), (0.382, 0.0, -0.152), dark_steel, bev=0.002),
    ]
    for dy in (-0.14, -0.07, 0.0, 0.07, 0.14):
        diffuser.append(cone(f"JetBell_{dy}", 0.019, 0.011, 0.024, (0.382, dy, -0.194), titanium, verts=24))
        diffuser.append(cyl(f"JetRing_{dy}", 0.020, 0.006, (0.382, dy, -0.205), dark_steel, verts=24, bev=0.001))
        diffuser.append(cyl(f"JetCore_{dy}", 0.008, 0.010, (0.382, dy, -0.203), brass_accent, verts=18, bev=0.0008))
    join("Part_Diffuser", diffuser)

    # ---- 2F. Side-Mounted 75 kHz / 300 kHz Dual ADCP & Optical Turbidity Array (y = +0.190) ----
    adcp = [
        box("AdcpMountPad", (0.088, 0.016, 0.088), (0.248, 0.168, 0.018), dark_steel, bev=0.004),
        cyl("AdcpBody", 0.032, 0.046, (0.248, 0.194, 0.018), dark_steel, axis="Y", verts=32, bev=0.0025),
        cyl("AdcpCollar", 0.036, 0.012, (0.248, 0.182, 0.018), titanium, axis="Y", verts=32, bev=0.0015),
        cyl("AdcpShroud", 0.034, 0.014, (0.248, 0.216, 0.018), titanium, axis="Y", verts=32, bev=0.0015),
        cyl("AdcpOptic", 0.011, 0.006, (0.248, 0.222, 0.018), lens, axis="Y", verts=24, bev=0.0006),
    ]
    for k in range(4):
        ang = k * math.pi / 2.0 + math.pi / 4.0
        tx = 0.248 + 0.018 * math.cos(ang)
        tz = 0.018 + 0.018 * math.sin(ang)
        adcp.append(cyl(f"AdcpTransBezel_{k}", 0.0085, 0.008, (tx, 0.220, tz), brass_accent, axis="Y", verts=20, bev=0.0008))
        adcp.append(cyl(f"AdcpTransFace_{k}", 0.006, 0.005, (tx, 0.223, tz), lens, axis="Y", verts=18, bev=0.0004))
    join("Part_ADCP", adcp)

    # ---- 2G. Top ROV Recovery Bail & Wet-Mate Umbilical Junction (atop rear dosing cap) ----
    umb = []
    bail_pts = [
        (0.245, -0.115, 0.125),
        (0.245, -0.115, 0.188),
        (0.245, -0.092, 0.208),
        (0.245, 0.092, 0.208),
        (0.245, 0.115, 0.188),
        (0.245, 0.115, 0.125),
    ]
    umb.append(tube_path("RovRecoveryBail", bail_pts, 0.0095, titanium, res=8))
    umb.append(cyl("BailBrassSleeve", 0.0135, 0.044, (0.245, 0.0, 0.208), brass_accent, axis="Y", verts=24, bev=0.0018))
    for sy in (-1, 1):
        umb.append(box(f"BailPad_{sy}", (0.036, 0.038, 0.014), (0.245, sy * 0.115, 0.138), dark_steel, bev=0.003))
    # Wet-mateable power & fiber-optic umbilical bulkhead box
    umb.append(box("UmbBox", (0.072, 0.078, 0.028), (0.235, -0.035, 0.146), dark_steel, bev=0.004))
    umb.append(cyl("WetMatePlug", 0.014, 0.028, (0.235, -0.035, 0.170), titanium, axis="Z", verts=24, bev=0.0015))
    umb.append(cyl("WetMateRing", 0.017, 0.008, (0.235, -0.035, 0.164), brass_accent, axis="Z", verts=24, bev=0.001))
    umb.append(cone("StrainBoot", 0.012, 0.007, 0.028, (0.235, -0.035, 0.196), rubber, axis="Z", verts=20))
    join("Part_Umbilical", umb)

    # =========================================================================
    # 3. HOTSPOT ANCHORS
    # =========================================================================
    anchor("Anchor_Chassis", (-0.16, 0.145, 0.085))
    anchor("Anchor_Tanks", (0.295, 0.0, 0.035))
    anchor("Anchor_Pumps", (0.335, -0.08, -0.082))
    anchor("Anchor_Intake", (0.255, -0.05, -0.146))
    anchor("Anchor_Diffuser", (0.395, 0.0, -0.192))
    anchor("Anchor_ADCP", (0.248, 0.228, 0.018))
    anchor("Anchor_Umbilical", (0.245, 0.0, 0.214))

    # =========================================================================
    # 4. STUDIO PREVIEW LIGHTING & CAMERA
    # =========================================================================
    bpy.ops.object.light_add(type="AREA", location=(1.2, 1.5, 1.4))
    key = bpy.context.active_object
    key.data.energy = 160
    key.data.size = 1.6
    key.rotation_euler = (math.radians(55), 0, math.radians(142))
    bpy.ops.object.light_add(type="AREA", location=(-1.4, 1.0, 0.7))
    fill = bpy.context.active_object
    fill.data.energy = 60
    fill.data.size = 1.8
    fill.rotation_euler = (math.radians(70), 0, math.radians(-120))
    bpy.ops.object.camera_add(location=(0.82, 1.18, 0.30))
    cam = bpy.context.active_object
    cam.data.lens = 50
    cam.rotation_euler = (Vector((-0.02, 0.0, -0.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.94, 0.94, 0.92, 1.0)
    bg.inputs[1].default_value = 0.9

    # ---- Export Draco GLB ----
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    os.makedirs(os.path.dirname(PREVIEW_PNG), exist_ok=True)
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
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 760
    scene.render.filepath = PREVIEW_PNG
    bpy.ops.render.render(write_still=True)
    print(f"CRAWLER_DISPENSER_BUILT glb={OUT_GLB} size_kb={os.path.getsize(OUT_GLB) / 1024.0:.1f}")


if __name__ == "__main__":
    build()
