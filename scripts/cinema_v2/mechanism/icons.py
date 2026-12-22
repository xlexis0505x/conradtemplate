"""
Reusable High-Detail Hexagonal Kaolin Platelet & Molecular Icon Mesh Builders.

Every prototype is authored once and instanced cleanly across the scene (per /3d-modelling skill):
  - Beveled 6-sided stacked kaolin crystal platelets (photoreal mineral geometry, NOT flat paper & NOT crumbly blobs!)
  - Extruded beveled '−', '+', and '+++' charge glyphs
  - Soft Fresnel electrostatic shell sphere & expanding pulse ring torus
  - Smooth parallel-transport (twist_mode='MINIMUM') beaded polymer curve builder
"""

import math
import bpy
import bmesh
from mathutils import Vector


def _apply_bevel_smooth(obj, width=0.004, segments=3, angle_deg=28.0):
    mod = obj.modifiers.new("Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_deg)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.data.shade_smooth()


def make_hex_platelet_mesh(name: str, radius: float = 0.092, height: float = 0.030, mat=None, stacked: bool = False):
    """
    Create a crisp, photoreal hexagonal kaolin crystal tablet with subtle layered basal cleavage
    and beveled edges so directional golden rake & blue caustic lights glint cleanly off its facets.
    """
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=6,
        radius1=radius,
        radius2=radius * 0.96,
        depth=height,
    )
    if stacked:
        # Second thin crystal terrace step on top face (signature real kaolin "booklet" look!)
        ret = bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=6,
            radius1=radius * 0.68,
            radius2=radius * 0.64,
            depth=height * 0.48,
        )
        for v in ret["verts"]:
            v.co.z += height * 0.46
            v.co.x += radius * 0.06
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    _apply_bevel_smooth(obj, width=radius * 0.085, segments=3, angle_deg=28.0)
    if mat:
        obj.data.materials.append(mat)
    # Remove temp object, return reusable mesh datablock!
    bpy.data.objects.remove(obj, do_unlink=True)
    return mesh


def make_bar_glyph_mesh(name: str, kind: str, length: float = 0.044, thickness: float = 0.011, depth: float = 0.008, mat=None):
    """Build clean extruded beveled '−', '+', or '+++' glyph mesh facing -Y (toward camera)."""
    def add_box(bm, cx, cz, sx, sz):
        m = bmesh.ops.create_cube(bm, size=1.0)
        for v in m["verts"]:
            v.co.x = v.co.x * sx + cx
            v.co.y = v.co.y * depth
            v.co.z = v.co.z * sz + cz

    bm = bmesh.new()
    if kind == "minus":
        add_box(bm, 0.0, 0.0, length, thickness)
    elif kind == "plus":
        add_box(bm, 0.0, 0.0, length, thickness)
        add_box(bm, 0.0, 0.0, thickness, length)
    elif kind == "triple_plus":
        s_len = length * 0.62
        s_th = thickness * 0.72
        for ox in (-length * 0.72, 0.0, length * 0.72):
            add_box(bm, ox, 0.0, s_len, s_th)
            add_box(bm, ox, 0.0, s_th, s_len)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    _apply_bevel_smooth(obj, width=thickness * 0.22, segments=2, angle_deg=35.0)
    if mat:
        obj.data.materials.append(mat)
    bpy.data.objects.remove(obj, do_unlink=True)
    return mesh


def make_sphere_mesh(name: str, radius: float, segs: int = 24, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=radius)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if mat:
        mesh.materials.append(mat)
    return mesh


def make_ring_mesh(name: str, major_r: float = 0.095, minor_r: float = 0.008, mat=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r,
        minor_radius=minor_r,
        major_segments=40,
        minor_segments=10,
        rotation=(math.pi / 2.0, 0.0, 0.0),  # Faces -Y camera directly!
    )
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.shade_smooth()
    mesh = o.data
    if mat:
        mesh.materials.append(mat)
    bpy.data.objects.remove(o, do_unlink=True)
    return mesh


def make_beaded_curve(name: str, pts, bevel_r: float, chain_mat, bead_mesh, bead_count: int, col, parent=None,
                      use_bezier: bool = True):
    """
    Create a glossy polymer curve with twist_mode='MINIMUM' (parallel transport -> zero snapping!)
    and optional bead spheres parented evenly along the curve via Hook-compatible coordinates.
    """
    cu = bpy.data.curves.new(name + "_Curve", "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 18
    cu.bevel_depth = bevel_r
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    cu.twist_mode = "MINIMUM"

    if use_bezier:
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            bp = sp.bezier_points[i]
            bp.co = Vector(p)
            bp.handle_left_type = "AUTO"
            bp.handle_right_type = "AUTO"
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p[0], p[1], p[2], 1.0)

    cu.materials.append(chain_mat)
    obj = bpy.data.objects.new(name, cu)
    col.objects.link(obj)
    if parent:
        obj.parent = parent

    beads = []
    if bead_mesh is not None and bead_count > 0:
        for bi in range(bead_count):
            t = bi / max(1, bead_count - 1)
            fi = t * (len(pts) - 1)
            i0 = min(len(pts) - 2, int(fi))
            frac = fi - i0
            p0, p1 = Vector(pts[i0]), Vector(pts[i0 + 1])
            b_obj = bpy.data.objects.new(f"{name}_Bead_{bi:02d}", bead_mesh)
            col.objects.link(b_obj)
            b_obj.parent = obj
            b_obj.location = p0.lerp(p1, frac)
            beads.append(b_obj)
    return obj, beads
