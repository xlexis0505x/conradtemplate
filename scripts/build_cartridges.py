"""
Ternary Reagent Cartridges (Chitosan / PAC / Anionic PAM) — Blender 5.x build.

Large, high-detail studio showcase of the three modular quick-swap reagent cartridges
used across both the Portable Dispenser and the Crawler-Mounted Subsea Dosing Module:
- Exact same industrial PBR palette matching Cinema v2 (Mat_Chitosan cyan, Mat_PAC amber, Mat_PAM pearl white, Mat_Titanium, Mat_DarkSteel, Mat_Brass, Mat_Rubber)
- Larger scale (~0.42 m tall, radius 0.072 m) with crisp bevels, radial bayonet locking lugs,
  top pressure-equalization brass ports, thin dark-steel calibration level rings,
  vertical protective retainer bars, and bottom nitrile O-ring + brass metering check-valve
"""

import math
import os
import bpy
from mathutils import Vector

REPO_ROOT = "/Users/williamy./Downloads/coalowl.com"
OUT_GLB = os.path.join(REPO_ROOT, "conrad.prototype", "models", "cartridges.glb")
PREVIEW_PNG = "/Users/williamy./.gemini/antigravity/brain/85cd014d-c4e8-434d-8e4b-56aa50f7ccbf/scratch/cartridges_preview.png"


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            block.remove(item)


def make_mat(name, color, roughness=0.45, metallic=0.0, clearcoat=0.0, clearcoat_roughness=0.12):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = clearcoat
        bsdf.inputs["Coat Roughness"].default_value = clearcoat_roughness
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


def box(name, size, loc, mat, bev=0.003, seg=3, rot=(0, 0, 0)):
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


def cyl(name, radius, depth, loc, mat, axis="Z", verts=48, bev=0.002):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if bev > 0:
        bevel(o, bev, 2)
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


def build_cartridge(name, cx, mat, titanium, dark_steel, brass, rubber):
    """Build one large high-detail reagent cartridge resting cleanly at z = -0.290."""
    # Center z = -0.055; vessel height = 0.310 (z = -0.210 .. +0.100); caps extend to -0.245 / +0.135;
    # bottom rubber base collar & brass valve rest at z = -0.290
    zc = -0.055
    parts = [
        # Main clearcoated reagent vessel
        cyl(f"{name}_Vessel", 0.072, 0.305, (cx, 0.0, zc), mat, verts=56, bev=0.004),

        # Machined titanium top & bottom locking caps
        cyl(f"{name}_CapTop", 0.080, 0.036, (cx, 0.0, zc + 0.162), titanium, verts=56, bev=0.004),
        cyl(f"{name}_CapTopBevel", 0.068, 0.016, (cx, 0.0, zc + 0.186), dark_steel, verts=48, bev=0.0025),
        cyl(f"{name}_TopPort", 0.020, 0.018, (cx, 0.0, zc + 0.200), brass, verts=6, bev=0.0018),
        cyl(f"{name}_CapTopRing", 0.082, 0.008, (cx, 0.0, zc + 0.146), dark_steel, verts=56, bev=0.0015),

        cyl(f"{name}_CapBot", 0.080, 0.036, (cx, 0.0, zc - 0.162), titanium, verts=56, bev=0.004),
        cyl(f"{name}_CapBotRing", 0.082, 0.008, (cx, 0.0, zc - 0.146), dark_steel, verts=56, bev=0.0015),

        # Bottom quick-dock nitrile isolation collar + brass metering check-valve (resting cleanly at z = -0.290)
        cyl(f"{name}_DockSkirt", 0.068, 0.030, (cx, 0.0, -0.246), dark_steel, verts=48, bev=0.003),
        cyl(f"{name}_ORing", 0.071, 0.012, (cx, 0.0, -0.260), rubber, verts=48, bev=0.002),
        cyl(f"{name}_BaseFoot", 0.064, 0.018, (cx, 0.0, -0.281), rubber, verts=48, bev=0.0025),
        cyl(f"{name}_ValveStem", 0.026, 0.036, (cx, 0.0, -0.268), brass, verts=28, bev=0.002),

        # Three thin dark-steel calibration level rings along the vessel
        cyl(f"{name}_GradHigh", 0.0742, 0.005, (cx, 0.0, zc + 0.075), dark_steel, verts=52, bev=0.0008),
        cyl(f"{name}_GradMid", 0.0742, 0.005, (cx, 0.0, zc), dark_steel, verts=52, bev=0.0008),
        cyl(f"{name}_GradLow", 0.0742, 0.005, (cx, 0.0, zc - 0.075), dark_steel, verts=52, bev=0.0008),

        # Clean vertical dark-steel protective retainer bars (front-left, front-right, rear-left, rear-right)
        box(f"{name}_GuardFL", (0.011, 0.014, 0.295), (cx - 0.064, 0.048, zc), dark_steel, bev=0.0022),
        box(f"{name}_GuardFR", (0.011, 0.014, 0.295), (cx + 0.064, 0.048, zc), dark_steel, bev=0.0022),
        box(f"{name}_GuardRL", (0.011, 0.014, 0.295), (cx - 0.064, -0.048, zc), dark_steel, bev=0.0022),
        box(f"{name}_GuardRR", (0.011, 0.014, 0.295), (cx + 0.064, -0.048, zc), dark_steel, bev=0.0022),
    ]

    # 4 radial bayonet locking lugs around top & bottom titanium caps
    for k in range(4):
        ang = k * (math.pi / 2.0) + math.pi / 4.0
        lx = cx + 0.081 * math.cos(ang)
        ly = 0.081 * math.sin(ang)
        parts.append(box(f"{name}_LugTop_{k}", (0.014, 0.020, 0.018), (lx, ly, zc + 0.164), titanium, bev=0.002, rot=(0, 0, ang)))
        parts.append(box(f"{name}_LugBot_{k}", (0.014, 0.020, 0.018), (lx, ly, zc - 0.164), titanium, bev=0.002, rot=(0, 0, ang)))

    return join(f"Part_Cartridge_{name}", parts)


def build():
    clear_scene()

    # Exact same studio-calibrated PBR material palette as the dispensers
    rubber = make_mat("Mat_Rubber", (0.014, 0.015, 0.018), roughness=0.82, metallic=0.04)
    titanium = make_mat("Mat_Titanium", (0.46, 0.48, 0.52), roughness=0.28, metallic=0.90)
    dark_steel = make_mat("Mat_DarkSteel", (0.11, 0.12, 0.135), roughness=0.36, metallic=0.86)
    brass = make_mat("Mat_Brass", (0.58, 0.45, 0.22), roughness=0.30, metallic=0.88)

    # Reagent colors calibrated to Cinema v2 (mechanism/palette.py)
    m_chitosan = make_mat("Mat_Chitosan", (0.04, 0.56, 0.88), roughness=0.16, clearcoat=0.78, clearcoat_roughness=0.10)
    m_pac = make_mat("Mat_PAC", (0.94, 0.42, 0.05), roughness=0.18, clearcoat=0.75, clearcoat_roughness=0.10)
    m_pam = make_mat("Mat_PAM", (0.84, 0.88, 0.90), roughness=0.16, clearcoat=0.88, clearcoat_roughness=0.08)

    # Build the 3 large reagent cartridges in a crisp gallery lineup
    build_cartridge("Chitosan", -0.225, m_chitosan, titanium, dark_steel, brass, rubber)
    build_cartridge("PAC", 0.0, m_pac, titanium, dark_steel, brass, rubber)
    build_cartridge("PAM", 0.225, m_pam, titanium, dark_steel, brass, rubber)

    # Hotspot Anchors (front-facing at y = +0.085)
    anchor("Anchor_Chitosan", (-0.225, 0.085, -0.045))
    anchor("Anchor_PAC", (0.0, 0.085, -0.045))
    anchor("Anchor_PAM", (0.225, 0.085, -0.045))

    # Studio Preview Lighting & Camera
    bpy.ops.object.light_add(type="AREA", location=(1.0, 1.3, 1.2))
    key = bpy.context.active_object
    key.data.energy = 125
    key.data.size = 1.4
    key.rotation_euler = (math.radians(55), 0, math.radians(142))
    bpy.ops.object.light_add(type="AREA", location=(-1.2, 0.8, 0.6))
    fill = bpy.context.active_object
    fill.data.energy = 45
    fill.data.size = 1.6
    fill.rotation_euler = (math.radians(70), 0, math.radians(-120))
    bpy.ops.object.camera_add(location=(0.62, 1.05, 0.16))
    cam = bpy.context.active_object
    cam.data.lens = 55
    cam.rotation_euler = (Vector((0, 0, -0.055)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.94, 0.94, 0.92, 1.0)
    bg.inputs[1].default_value = 0.9

    # Export Draco GLB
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
    scene.render.resolution_x = 1100
    scene.render.resolution_y = 760
    scene.render.filepath = PREVIEW_PNG
    bpy.ops.render.render(write_still=True)
    print(f"CARTRIDGES_BUILT glb={OUT_GLB} size_kb={os.path.getsize(OUT_GLB) / 1024.0:.1f}")


if __name__ == "__main__":
    build()
