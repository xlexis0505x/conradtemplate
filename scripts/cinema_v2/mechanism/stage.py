"""
Abyssal Optical Stage, Lighting Rig & Continuous 85 mm Cinema Camera
(Matches delivered film's macro.py look exactly: AgX High Contrast, Fog Glow, deep teal falloff).
"""

import math
import random
import bpy
from mathutils import Vector
from .icons import make_sphere_mesh
from .solver import (
    FRAME_START,
    FRAME_END,
    BEAT_A_END,
    BEAT_B_END,
    BEAT_C_END,
    BEAT_D_END,
    BEAT_E_START,
)


def _add_area_lamp(name, pos, rgb, energy, size, target, col, shadow=True):
    d = bpy.data.lights.new(name, type="AREA")
    d.shape = "DISK"
    d.energy = energy
    d.color = rgb
    d.size = size
    d.use_shadow = shadow
    o = bpy.data.objects.new(name, d)
    col.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def _build_radial_abyssal_backdrop(col):
    m = bpy.data.materials.new("Mech / Abyssal Backdrop")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    lk = nt.links.new
    coord = nt.nodes.new("ShaderNodeTexCoord")
    dist = nt.nodes.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (0.62, 0.5, 0.68)
    lk(coord.outputs["Generated"], dist.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    r = ramp.color_ramp
    r.elements[0].color = (0.008, 0.115, 0.195, 1.0)
    r.elements[1].position = 0.68
    r.elements[1].color = (0.0003, 0.0022, 0.009, 1.0)
    r.elements.new(0.30).color = (0.0018, 0.022, 0.048, 1.0)
    lk(dist.outputs["Value"], ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    lk(ramp.outputs[0], em.inputs[0])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lk(em.outputs[0], out.inputs[0])

    mesh = bpy.data.meshes.new("Mech / Backdrop Plane")
    mesh.from_pydata([(-8.5, 6.2, -5.8), (8.5, 6.2, -5.8), (8.5, 6.2, 4.8), (-8.5, 6.2, 4.8)], [], [(0, 1, 2, 3)])
    mesh.materials.append(m)
    o = bpy.data.objects.new("Mech / Abyssal Backdrop", mesh)
    o.visible_shadow = False
    col.objects.link(o)


def _build_static_depth_dust(mats: dict, col):
    """~130 static out-of-focus bokeh dust motes for underwater depth (NOT animated with chemicals)."""
    rng = random.Random(777)
    cool_m = make_sphere_mesh("Proto_DustCool", 0.011, segs=10, mat=mats["dust_cool"])
    warm_m = make_sphere_mesh("Proto_DustWarm", 0.010, segs=10, mat=mats["dust_warm"])
    for i in range(130):
        m = cool_m if i % 4 != 0 else warm_m
        o = bpy.data.objects.new(f"DustMote_{i:03d}", m)
        o.visible_shadow = False
        o.location = (rng.uniform(-2.9, 2.9), rng.uniform(-1.6, 3.8), rng.uniform(-2.1, 1.7))
        sc = rng.uniform(0.45, 1.65)
        o.scale = (sc, sc, sc)
        col.objects.link(o)


def build_stage_and_camera(sched: dict, mats: dict, col, width: int = 1920, samples: int = 16):
    scene = bpy.context.scene
    scene.name = "MECHANISM / Hexagonal Flocculation"
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.render.resolution_x = width
    scene.render.resolution_y = round(width * 9 / 16)
    scene.render.resolution_percentage = 100
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15
    scene.render.use_motion_blur = False

    scene.view_settings.view_transform = "AgX"
    for lk in ("AgX - High Contrast", "AgX - Medium High Contrast", "None"):
        try:
            scene.view_settings.look = lk
            break
        except TypeError:
            continue
    scene.view_settings.exposure = -0.35

    ee = scene.eevee
    ee.shadow_pool_size = "1024"
    ee.taa_render_samples = samples
    ee.use_raytracing = False
    ee.volumetric_tile_size = "4"
    ee.volumetric_samples = 24
    ee.use_volumetric_shadows = False
    ee.use_fast_gi = True
    ee.fast_gi_method = "AMBIENT_OCCLUSION_ONLY"
    ee.fast_gi_distance = 0.55

    # World
    world = bpy.data.worlds.new("Mech / Abyss World")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.001, 0.008, 0.018, 1.0)
    bg.inputs[1].default_value = 0.45
    scene.world = world

    # Compositor — Fog Glow (matches delivered film's optical sheen!)
    scene.render.use_compositing = True
    g = bpy.data.node_groups.new("Mech / Lens Diffusion", "CompositorNodeTree")
    scene.compositing_node_group = g
    g.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    n = g.nodes
    lk = g.links.new
    rl = n.new("CompositorNodeRLayers")
    gl = n.new("CompositorNodeGlare")
    gl.inputs["Type"].default_value = "Fog Glow"
    gl.inputs["Quality"].default_value = "High"
    gl.inputs["Threshold"].default_value = 0.85
    gl.inputs["Strength"].default_value = 0.46
    gl.inputs["Size"].default_value = 7
    out = n.new("NodeGroupOutput")
    lk(rl.outputs["Image"], gl.inputs[0])
    lk(gl.outputs[0], out.inputs[0])

    _build_radial_abyssal_backdrop(col)
    _build_static_depth_dust(mats, col)

    # Exact 4-light photoreal studio rig from delivered macro.py (follows sink gently!)
    light_rig = bpy.data.objects.new("Mech / LightRig", None)
    col.objects.link(light_rig)
    for f in range(FRAME_START, FRAME_END + 1, 8):
        light_rig.location = (0.0, 0.0, sched["sink_z"](f))
        light_rig.keyframe_insert(data_path="location", frame=f)

    _add_area_lamp("Mech / Blue Caustic", (1.6, 2.2, 1.4), (0.05, 0.72, 1.0), 165.0, 1.6, (0.0, 0.0, 0.0), col, shadow=True).parent = light_rig
    _add_area_lamp("Mech / Golden Rake", (-2.1, 1.2, 1.3), (1.0, 0.56, 0.20), 92.0, 1.5, (0.0, 0.0, 0.0), col, shadow=True).parent = light_rig
    _add_area_lamp("Mech / Soft Key", (0.2, -3.2, 1.6), (1.0, 0.90, 0.80), 42.0, 2.4, (0.0, 0.0, 0.0), col, shadow=True).parent = light_rig
    _add_area_lamp("Mech / Bottom Return", (0.8, -1.0, -2.4), (0.22, 0.64, 0.88), 28.0, 2.0, (0.0, 0.0, 0.0), col, shadow=False).parent = light_rig

    # Continuous 62 mm cinematic camera tracking the sinking macro-floc
    cam_d = bpy.data.cameras.new("MechCamera")
    cam_d.lens = 58.0
    cam_d.clip_start = 0.05
    cam_d.clip_end = 40.0
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = 3.2
    cam_d.dof.aperture_blades = 8
    cam_o = bpy.data.objects.new("MechCamera", cam_d)
    col.objects.link(cam_o)
    scene.camera = cam_o

    def cam_pose(f):
        sz = sched["sink_z"](f)
        if f <= BEAT_A_END:
            return Vector((0.0, -5.45, 0.14 + sz)), Vector((0.0, 0.0, 0.04 + sz))
        if f <= BEAT_B_END:
            u = (f - BEAT_A_END) / float(BEAT_B_END - BEAT_A_END)
            return Vector((0.28 * math.sin(u * 1.1), -5.20 + 0.55 * u, 0.12 + sz)), Vector((0.0, 0.0, 0.02 + sz))
        if f <= BEAT_C_END:
            u = (f - BEAT_B_END) / float(BEAT_C_END - BEAT_B_END)
            return Vector((0.25 - 0.55 * u, -4.65 + 0.45 * u, 0.10 + sz)), Vector((0.0, 0.0, 0.0 + sz))
        if f <= BEAT_D_END:
            u = (f - BEAT_C_END) / float(BEAT_D_END - BEAT_C_END)
            ang = -0.35 + 0.72 * u
            dist = 3.85 - 0.45 * u
            return Vector((dist * math.sin(ang), -dist * math.cos(ang), 0.16 + sz)), Vector((0.0, 0.0, 0.0 + sz))
        u = (f - BEAT_E_START) / float(FRAME_END - BEAT_E_START)
        return Vector((1.05, -3.35 - 0.65 * u, 0.18 + sz * 0.85)), Vector((0.0, 0.0, sz * 0.96))

    prev = None
    for f in list(range(FRAME_START, FRAME_END, 4)) + [FRAME_END]:
        p, t = cam_pose(f)
        cam_o.location = p
        rot = (t - p).to_track_quat("-Z", "Y").to_euler()
        if prev:
            rot.make_compatible(prev)
        cam_o.rotation_euler = rot
        prev = rot
        cam_d.dof.focus_distance = (t - p).length
        cam_o.keyframe_insert(data_path="location", frame=f)
        cam_o.keyframe_insert(data_path="rotation_euler", frame=f)
        cam_d.dof.keyframe_insert(data_path="focus_distance", frame=f)

    return cam_o
