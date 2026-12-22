"""
Shared Blender 5.3 Procedural Modelling, Animation (channelbag API), and Node Graph Helpers.
"""

import math
import bpy


def clear_entire_scene():
    """Completely reset Blender scene data blocks cleanly for deterministic builds."""
    if bpy.context.active_object and bpy.context.active_object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    for block in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.curves,
        bpy.data.metaballs,
        bpy.data.cameras,
        bpy.data.lights,
        bpy.data.actions,
        bpy.data.textures,
        bpy.data.node_groups,
        bpy.data.worlds,
    ):
        for item in list(block):
            block.remove(item)

    master_col = bpy.context.scene.collection
    for col in list(bpy.data.collections):
        if col != master_col:
            bpy.data.collections.remove(col)


def get_or_create_collection(name: str, parent=None, hide_render: bool = False):
    """Create or fetch a named scene collection."""
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
        target_parent = parent or bpy.context.scene.collection
        target_parent.children.link(col)
    col.hide_render = hide_render
    col.hide_viewport = hide_render
    return col


def move_to_collection(obj, col):
    """Link object exclusively into target collection."""
    for existing in list(obj.users_collection):
        existing.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def smooth_shade(obj):
    if obj.type == "MESH" and obj.data:
        obj.data.shade_smooth()


def apply_mod(obj, mod):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def add_bevel(obj, width: float, segments: int = 3, angle_deg: float = 30.0, apply: bool = True):
    """Apply angle-limited bevel + weighted normals for crisp machined film highlights."""
    if width <= 0:
        return
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_deg)
    mod.harden_normals = False
    if apply:
        apply_mod(obj, mod)


def box(name, size, loc=(0, 0, 0), mat=None, bev=0.008, seg=3, rot=(0, 0, 0), col=None, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev > 0:
        add_bevel(o, bev, seg)
    smooth_shade(o)
    if mat is not None:
        o.data.materials.append(mat)
    if col is not None:
        move_to_collection(o, col)
    if parent is not None:
        o.parent = parent
    return o


def cyl(name, radius, depth, loc=(0, 0, 0), mat=None, axis="Z", verts=32, bev=0.003,
        rot_override=None, col=None, parent=None):
    if rot_override is not None:
        rot = rot_override
    else:
        rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if bev > 0:
        add_bevel(o, bev, 2)
    smooth_shade(o)
    if mat is not None:
        o.data.materials.append(mat)
    if col is not None:
        move_to_collection(o, col)
    if parent is not None:
        o.parent = parent
    return o


def cone(name, r1, r2, depth, loc=(0, 0, 0), mat=None, axis="Z", verts=32, bev=0.002,
         rot_override=None, col=None, parent=None):
    if rot_override is not None:
        rot = rot_override
    else:
        rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cone_add(
        vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot
    )
    o = bpy.context.active_object
    o.name = name
    if bev > 0:
        add_bevel(o, bev, 2)
    smooth_shade(o)
    if mat is not None:
        o.data.materials.append(mat)
    if col is not None:
        move_to_collection(o, col)
    if parent is not None:
        o.parent = parent
    return o


def torus(name, major_r, minor_r, loc=(0, 0, 0), mat=None, axis="Z", major_seg=36, minor_seg=14,
          col=None, parent=None):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r,
        minor_radius=minor_r,
        major_segments=major_seg,
        minor_segments=minor_seg,
        location=loc,
        rotation=rot,
    )
    o = bpy.context.active_object
    o.name = name
    smooth_shade(o)
    if mat is not None:
        o.data.materials.append(mat)
    if col is not None:
        move_to_collection(o, col)
    if parent is not None:
        o.parent = parent
    return o


def tube_path(name, pts, radius, mat=None, res=8, spline_type="BEZIER", convert_mesh=True,
              col=None, parent=None):
    """Build smooth 3D hose/pipe/arch along control points."""
    curve = bpy.data.curves.new(name + "_Curve", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = res
    curve.resolution_u = 20
    curve.use_fill_caps = True

    if spline_type == "BEZIER":
        spline = curve.splines.new("BEZIER")
        spline.bezier_points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            bp = spline.bezier_points[i]
            bp.co = p
            bp.handle_left_type = "AUTO"
            bp.handle_right_type = "AUTO"
    else:
        spline = curve.splines.new("POLY")
        spline.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            spline.points[i].co = (p[0], p[1], p[2], 1.0)

    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    if convert_mesh:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target="MESH")
        obj = bpy.context.active_object
        smooth_shade(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    if col is not None:
        move_to_collection(obj, col)
    if parent is not None:
        obj.parent = parent
    return obj


def join_meshes(name, objs, col=None, parent=None):
    """Join a list of mesh objects cleanly into one multi-material hero part."""
    valid = [o for o in objs if o is not None and o.type == "MESH"]
    if not valid:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in valid:
        o.select_set(True)
    bpy.context.view_layer.objects.active = valid[0]
    if len(valid) > 1:
        bpy.ops.object.join()
    res = bpy.context.active_object
    res.name = name
    if res.data:
        res.data.name = name + "_Mesh"
    if col is not None:
        move_to_collection(res, col)
    if parent is not None:
        res.parent = parent
    return res


def kf(obj, frame: int, loc=None, rot=None, sca=None):
    """Insert location, rotation, or scale keyframes."""
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert(data_path="location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if sca is not None:
        obj.scale = sca
        obj.keyframe_insert(data_path="scale", frame=frame)


def iter_fcurves(obj):
    """Iterate F-Curves safely using Blender 5.3 channelbag API."""
    if not obj or not obj.animation_data or not obj.animation_data.action:
        return
    action = obj.animation_data.action
    if hasattr(action, "layers") and action.layers:
        for layer in action.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            yield fc


def set_interpolation(obj, mode="BEZIER", easing="EASE_IN_OUT"):
    for fc in iter_fcurves(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = mode
            kp.easing = easing


def add_fcurve_noise(obj, data_path_filter: str, strengths=(0.02, 0.02, 0.02), scale=18.0, seed=0):
    """Attach procedural F-Curve Noise modifiers via Blender 5.3 channelbag API."""
    for fc in iter_fcurves(obj):
        if data_path_filter and data_path_filter not in fc.data_path:
            continue
        idx = fc.array_index
        amp = strengths[idx] if idx < len(strengths) else strengths[0]
        if amp <= 0.0:
            continue
        mod = fc.modifiers.new(type="NOISE")
        mod.scale = scale
        mod.strength = amp
        mod.phase = idx * 31.7 + seed * 17.3
        mod.offset = seed * 9.13


# ─── Geometry Nodes Compact Wiring Helpers ────────────────────────────────────
def gn_math(nt, op, a=None, b=None, c=None, clamp=False, loc=(0, 0)):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    n.location = loc
    for idx, val in enumerate((a, b, c)):
        if val is not None:
            if isinstance(val, (int, float)):
                n.inputs[idx].default_value = float(val)
            else:
                nt.links.new(val, n.inputs[idx])
    return n.outputs[0]


def gn_vmath(nt, op, a=None, b=None, scale=None, loc=(0, 0)):
    n = nt.nodes.new("ShaderNodeVectorMath")
    n.operation = op
    n.location = loc
    if a is not None:
        if isinstance(a, (tuple, list)):
            n.inputs[0].default_value = a
        else:
            nt.links.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, (tuple, list)):
            n.inputs[1].default_value = b
        else:
            nt.links.new(b, n.inputs[1])
    if scale is not None:
        if isinstance(scale, (int, float)):
            n.inputs["Scale"].default_value = float(scale)
        else:
            nt.links.new(scale, n.inputs["Scale"])
    return n


def gn_sep_xyz(nt, vec_socket, loc=(0, 0)):
    n = nt.nodes.new("ShaderNodeSeparateXYZ")
    n.location = loc
    nt.links.new(vec_socket, n.inputs["Vector"])
    return n.outputs["X"], n.outputs["Y"], n.outputs["Z"]


def gn_comb_xyz(nt, x=0.0, y=0.0, z=0.0, loc=(0, 0)):
    n = nt.nodes.new("ShaderNodeCombineXYZ")
    n.location = loc
    for idx, val in enumerate((x, y, z)):
        if isinstance(val, (int, float)):
            n.inputs[idx].default_value = float(val)
        elif val is not None:
            nt.links.new(val, n.inputs[idx])
    return n.outputs["Vector"]


def gn_map_range(nt, val, fmin, fmax, tmin, tmax, clamp=True, smooth=True, loc=(0, 0)):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.data_type = "FLOAT"
    n.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
    n.clamp = clamp
    n.location = loc
    if isinstance(val, (int, float)):
        n.inputs["Value"].default_value = float(val)
    else:
        nt.links.new(val, n.inputs["Value"])
    for key, v in (("From Min", fmin), ("From Max", fmax), ("To Min", tmin), ("To Max", tmax)):
        if isinstance(v, (int, float)):
            n.inputs[key].default_value = float(v)
        else:
            nt.links.new(v, n.inputs[key])
    return n.outputs["Result"]
