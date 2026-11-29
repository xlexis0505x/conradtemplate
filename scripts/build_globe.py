"""
Contract globe — Blender 5.x headless build.

Run:  /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/build_globe.py

- Ocean: smooth satin dark sphere (radius 1).
- Land: ~Natural Earth 110m land (public domain) sampled on a Fibonacci lattice into flat
  hex "dots" aligned to the sphere normal, merged into ONE mesh (matte).
- Anchor_<id> empties at each contract region (lat/lng) so the engine can project hotspots.
- Exported as Draco GLB to conrad.prototype/models/globe.glb
"""

import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = "/Users/williamy./Downloads/coalowl.com"
LAND = os.path.join(ROOT, "scripts", "data", "ne_110m_land.geojson")
OUT_GLB = os.path.join(ROOT, "conrad.prototype", "models", "globe.glb")
PREVIEW_PNG = os.environ.get("GLOBE_PREVIEW", "/tmp/globe/preview.png")

DOT_COUNT = 14000
DOT_RADIUS = 0.0085
LAND_R = 1.001

REGIONS = {
    "ccz": (13.0, -135.0),
    "cook": (-21.0, -160.0),
    "cioc": (-10.0, 75.0),
    "wpb": (15.0, 160.0),
    "ior": (-25.0, 68.0),
    "mar": (26.0, -45.0),
    "wps": (20.0, 150.0),
    "cndr": (30.0, 122.0),
}


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            block.remove(item)


def make_mat(name, color, roughness, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Metallic"].default_value = metallic
    return m


def load_polys():
    with open(LAND) as f:
        data = json.load(f)
    polys = []
    for feat in data["features"]:
        g = feat["geometry"]
        sets = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for rings in sets:
            outer = rings[0]
            xs = [p[0] for p in outer]
            ys = [p[1] for p in outer]
            holes = rings[1:]
            polys.append((min(xs), max(xs), min(ys), max(ys), outer, holes))
    return polys


def in_ring(x, y, ring):
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def is_land(lng, lat, polys):
    for x0, x1, y0, y1, outer, holes in polys:
        if lng < x0 or lng > x1 or lat < y0 or lat > y1:
            continue
        if in_ring(lng, lat, outer) and not any(in_ring(lng, lat, h) for h in holes):
            return True
    return False


def sph(lat, lng, r=1.0):
    la, lo = math.radians(lat), math.radians(lng)
    return Vector((r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)))


def build_land(polys, mat):
    bm = bmesh.new()
    golden = math.pi * (3.0 - math.sqrt(5.0))
    kept = 0
    for i in range(DOT_COUNT):
        z = 1.0 - 2.0 * (i + 0.5) / DOT_COUNT
        lat = math.degrees(math.asin(z))
        lng = ((math.degrees(golden * i) + 180.0) % 360.0) - 180.0
        if not is_land(lng, lat, polys):
            continue
        n = sph(lat, lng).normalized()
        up = Vector((0, 0, 1)) if abs(n.z) < 0.99 else Vector((1, 0, 0))
        t = n.cross(up).normalized()
        b = n.cross(t).normalized()
        c = n * LAND_R
        ring = []
        for k in range(6):
            a = k * math.pi / 3.0
            ring.append(bm.verts.new(c + (t * math.cos(a) + b * math.sin(a)) * DOT_RADIUS))
        center = bm.verts.new(c + n * 0.0012)
        for k in range(6):
            bm.faces.new((center, ring[k], ring[(k + 1) % 6]))
        kept += 1
    mesh = bpy.data.meshes.new("Land_Dots")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Land_Dots", mesh)
    bpy.context.collection.objects.link(obj)
    for p in mesh.polygons:
        p.use_smooth = False
    obj.data.materials.append(mat)
    print("land dots:", kept)
    return obj


def main():
    clear_scene()
    polys = load_polys()

    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1.0)
    ocean = bpy.context.active_object
    ocean.name = "Ocean"
    bpy.ops.object.shade_smooth()
    ocean.data.materials.append(make_mat("Mat_Ocean", (0.020, 0.040, 0.050), 0.42, 0.0))

    land = build_land(polys, make_mat("Mat_Land", (0.46, 0.52, 0.52), 0.55, 0.0))

    anchors = []
    for rid, (lat, lng) in REGIONS.items():
        e = bpy.data.objects.new("Anchor_" + rid, None)
        e.empty_display_size = 0.02
        e.location = sph(lat, lng, 1.0)
        bpy.context.collection.objects.link(e)
        anchors.append(e)

    bpy.ops.object.select_all(action="DESELECT")
    for o in [ocean, land] + anchors:
        o.select_set(True)
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB, export_format="GLB", use_selection=True, export_apply=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
        export_materials="EXPORT",
    )
    print("exported", OUT_GLB, os.path.getsize(OUT_GLB))

    # preview render
    scene = bpy.context.scene
    engines = [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    scene.render.resolution_x = 900
    scene.render.resolution_y = 900
    scene.world = bpy.data.worlds.new("W")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.012, 0.013, 1)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    bpy.context.collection.objects.link(cam)
    target = sph(15, -135, 4.2)
    cam.location = target
    cam.rotation_euler = (-target).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.context.collection.objects.link(sun)
    scene.render.filepath = PREVIEW_PNG
    os.makedirs(os.path.dirname(PREVIEW_PNG), exist_ok=True)
    bpy.ops.render.render(write_still=True)


main()
