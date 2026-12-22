"""
Build 3D chemical callout text meshes for BioRelayScene (labels.glb) — Blender 5.x.

Generates extruded crisp white 3D labels matching the Dec 19–21, 2026 formulation:
  - Label_Chitosan    : "CHITOSAN (0.5%)"
  - Label_Sediment    : "KAOLIN CLAY (-)"
  - Label_PAC         : "PAC (10 mg/mL)"
  - Label_PAM         : "ANIONIC PAM"
  - Label_Solidifier  : "SOLIDIFIER (20%)"
  - Label_PoreWater   : "PORE WATER"
  - Label_Deposit     : "STABILISED FLOC"

Exports Draco-compressed GLB to conrad.prototype/models/labels.glb with local
coordinates matching the original labels.glb (left-aligned at x=0, height ~0.062,
facing -Y in Blender so it faces +Z toward the Three.js camera).
"""

import math
import os
import bpy
from mathutils import Vector

REPO_ROOT = "/Users/williamy./Downloads/coalowl.com"
OUT_GLB = os.path.join(REPO_ROOT, "conrad.prototype", "models", "labels.glb")

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/HelveticaNeue.ttc",
]

LABEL_SPECS = [
    ("Label_Chitosan",   "CHITOSAN (0.5%)"),
    ("Label_Sediment",   "KAOLIN CLAY (-)"),
    ("Label_PAC",        "PAC (10 mg/mL)"),
    ("Label_PAM",        "ANIONIC PAM"),
    ("Label_Solidifier", "SOLIDIFIER (20%)"),
    ("Label_PoreWater",  "PORE WATER"),
    ("Label_Deposit",    "STABILISED FLOC"),
]


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.fonts):
        for item in list(block):
            block.remove(item)


def load_font():
    for fp in FONT_CANDIDATES:
        if os.path.exists(fp):
            try:
                return bpy.data.fonts.load(fp)
            except Exception:
                continue
    return None


def make_label_mat(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.98, 0.99, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.96, 0.98, 1.0, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.85
    return mat


def build_label(obj_name, text, font):
    curve = bpy.data.curves.new(name=obj_name, type="FONT")
    curve.body = text
    curve.size = 0.088
    curve.extrude = 0.0022
    curve.bevel_depth = 0.0005
    curve.bevel_resolution = 1
    curve.resolution_u = 4
    curve.align_x = "LEFT"
    curve.align_y = "CENTER"
    if font is not None:
        curve.font = font

    obj = bpy.data.objects.new(obj_name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = (math.pi / 2.0, 0.0, 0.0)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    mesh_obj = bpy.context.active_object
    mesh_obj.name = obj_name
    mesh_obj.data.name = obj_name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Normalize height to 0.062 m and left-align at x=0, center y/z at 0
    bpy.context.view_layer.update()
    pts = [v.co for v in mesh_obj.data.vertices]
    min_x = min(p.x for p in pts)
    min_y = min(p.y for p in pts)
    max_y = max(p.y for p in pts)
    min_z = min(p.z for p in pts)
    max_z = max(p.z for p in pts)
    h = max(1e-4, max_z - min_z)
    sc = 0.062 / h
    cx = min_x
    cy = 0.5 * (min_y + max_y)
    cz = 0.5 * (min_z + max_z)
    for v in mesh_obj.data.vertices:
        v.co = Vector(((v.co.x - cx) * sc, (v.co.y - cy) * sc, (v.co.z - cz) * sc))
    mesh_obj.data.update()

    # Keep flat-ish crisp front normal look
    for poly in mesh_obj.data.polygons:
        poly.use_smooth = False

    mat = make_label_mat(f"{obj_name}_Mat")
    mesh_obj.data.materials.append(mat)
    return mesh_obj


def main():
    clear_scene()
    font = load_font()
    for name, text in LABEL_SPECS:
        obj = build_label(name, text, font)
        print(f"BUILT_LABEL {name} verts={len(obj.data.vertices)} dims={tuple(round(x, 3) for x in obj.dimensions)}")

    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_materials="EXPORT",
    )
    print(f"LABELS_EXPORTED glb={OUT_GLB} size_kb={os.path.getsize(OUT_GLB) / 1024.0:.1f}")


if __name__ == "__main__":
    main()
