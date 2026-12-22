"""
30-Second (720-Frame @ 24 fps) Theatrical Cinematography, Grid-Free Volumetrics & Blender 5.3 Compositor.

Updated Pacing (Exact User Request):
  Shot 1 (f1–132   |  0.0– 5.5 s | 32 mm f/3.2) : Abyssal Arrival & Curved Crawler Harvesting Nodules
  Shot 2 (f133–216 |  5.5– 9.0 s | 36 mm f/3.0) : Plume Hazard & Rear Dosing Module Reveal (ADCP Lock f198)
  Shot 3 (f217–348 |  9.0–14.5 s | 34 mm f/3.0) : Fast Sequential 3-Chemical Release (Chitosan -> PAC -> Anionic PAM)
  Shot 4 (f349–599 | 14.5–25.0 s | 50 mm f/2.8) : Slow-Motion Cooperative Showcase (10.5s!) — How Chitosan + PAC + Anionic PAM
                                                  work together to build large heavy macro-flocs that plunge & settle!
  Shot 5 (f600–720 | 25.0–30.0 s | 28 mm f/4.0) : Wide Zoom-Out Finale starting right at 25.0 s (f600)!
"""

import math
import bpy
from . import (
    FPS,
    FRAME_START,
    FRAME_END,
    SLOWMO_START,
    ZOOMOUT_START,
    crawler_x_at_frame,
)
from .utils import (
    get_or_create_collection,
    kf,
    set_interpolation,
    add_fcurve_noise,
)


def _make_tracked_camera(name, lens_mm, fstop, col, parent=None):
    target = bpy.data.objects.new(f"{name}_FocusTarget", None)
    target.empty_display_type = "SPHERE"
    target.empty_display_size = 0.18
    col.objects.link(target)
    if parent is not None:
        target.parent = parent

    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.08
    cam_data.clip_end = 120.0
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = target
    cam_data.dof.aperture_fstop = fstop

    cam_obj = bpy.data.objects.new(name, cam_data)
    col.objects.link(cam_obj)
    if parent is not None:
        cam_obj.parent = parent

    trk = cam_obj.constraints.new(type="TRACK_TO")
    trk.target = target
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"
    return cam_obj, target


def _bind_camera_marker(scene, name: str, frame: int, cam_obj):
    marker = scene.timeline_markers.new(name=name, frame=frame)
    marker.camera = cam_obj
    return marker


def _build_abyssal_cinematic_fill_lights(col, crawler_root):
    rim_d = bpy.data.lights.new("CompanionROV_RimArea", type="AREA")
    rim_d.energy = 1550.0
    rim_d.size = 4.6
    rim_d.color = (0.58, 0.84, 1.0)
    rim = bpy.data.objects.new("CompanionROV_RimArea", rim_d)
    col.objects.link(rim)
    rim.parent = crawler_root
    rim.location = (1.2, -4.4, 3.8)
    rim.rotation_euler = (math.radians(54.0), 0.0, math.radians(-18.0))

    fill_d = bpy.data.lights.new("CompanionROV_StarboardFill", type="AREA")
    fill_d.energy = 1050.0
    fill_d.size = 3.6
    fill_d.color = (0.72, 0.88, 0.98)
    fill = bpy.data.objects.new("CompanionROV_StarboardFill", fill_d)
    col.objects.link(fill)
    fill.parent = crawler_root
    fill.location = (2.8, 3.8, 2.2)
    fill.rotation_euler = (math.radians(64.0), 0.0, math.radians(135.0))

    # Gentle cyan-teal subsurface bounce lighting up the Slow-Mo Hero Cooperative Floc Cluster!
    wake_d = bpy.data.lights.new("Wake_SubsurfaceBounce", type="POINT")
    wake_d.energy = 165.0
    wake_d.color = (0.45, 0.84, 1.0)
    wake_d.shadow_soft_size = 0.72
    wake = bpy.data.objects.new("Wake_SubsurfaceBounce", wake_d)
    col.objects.link(wake)
    wake.parent = crawler_root
    wake.location = (3.40, -0.45, 0.72)


def _setup_world_and_compositor(scene):
    world = bpy.data.worlds.new("AbyssalOceanWorld")
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.002, 0.008, 0.016, 1.0)
        bg.inputs["Strength"].default_value = 0.35
    scene.world = world

    scene.view_settings.view_transform = "AgX"
    for look_candidate in ("AgX - Medium High Contrast", "Medium High Contrast", "None"):
        try:
            scene.view_settings.look = look_candidate
            break
        except TypeError:
            continue
    scene.view_settings.exposure = 0.18
    scene.view_settings.gamma = 1.0

    scene.render.use_compositing = True
    ng = bpy.data.node_groups.new("AbyssalCinemaCompositor", "CompositorNodeTree")
    ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = ng

    rl = ng.nodes.new("CompositorNodeRLayers")
    rl.location = (-520, 0)

    glare = ng.nodes.new("CompositorNodeGlare")
    glare.location = (-200, 0)
    glare.inputs["Type"].default_value = "Fog Glow"
    glare.inputs["Threshold"].default_value = 0.78
    glare.inputs["Size"].default_value = 7
    glare.inputs["Strength"].default_value = 0.22

    lens = ng.nodes.new("CompositorNodeLensdist")
    lens.location = (110, 0)
    lens.inputs["Distortion"].default_value = -0.010
    lens.inputs["Dispersion"].default_value = 0.006
    lens.inputs["Fit"].default_value = True

    out = ng.nodes.new("NodeGroupOutput")
    out.location = (400, 0)

    ng.links.new(rl.outputs["Image"], glare.inputs["Image"])
    ng.links.new(glare.outputs["Image"], lens.inputs["Image"])
    ng.links.new(lens.outputs["Image"], out.inputs["Image"])


def configure_render_engine(scene, engine: str = "eevee", res_x: int = 1920, res_y: int = 1080, motion_blur: bool = False):
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END
    scene.render.fps = FPS
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_motion_blur = motion_blur
    scene.render.motion_blur_shutter = 0.45

    if engine.lower() == "cycles":
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for dev in prefs.devices:
            dev.use = (dev.type == "METAL")
        scene.cycles.device = "GPU"
        scene.cycles.samples = 96
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.025
        scene.cycles.use_denoising = True
        scene.cycles.volume_step_rate = 1.6
        scene.cycles.volume_max_steps = 64
        scene.cycles.max_bounces = 6
        scene.cycles.volume_bounces = 2
    else:
        scene.render.engine = "BLENDER_EEVEE"
        ee = scene.eevee
        ee.use_raytracing = False
        ee.taa_render_samples = 16
        ee.use_shadows = True
        ee.shadow_ray_count = 1
        ee.shadow_step_count = 4
        ee.shadow_resolution_scale = 0.85
        ee.motion_blur_steps = 1
        # CRITICAL FIX #1: tile_size="4" (NEVER "16"!) + 32 samples eliminates ALL volumetric grid/polka-dot artifacts cleanly AND renders fast!
        ee.volumetric_start = 0.25
        ee.volumetric_end = 34.0
        ee.volumetric_tile_size = "4"
        ee.volumetric_samples = 32
        ee.volumetric_sample_distribution = 0.82
        ee.use_volumetric_shadows = False
        ee.volumetric_light_clamp = 16.0


def build_cinematography_and_render_setup(crawler_root, engine: str = "eevee", res_x: int = 1920, res_y: int = 1080) -> dict:
    scene = bpy.context.scene
    col = get_or_create_collection("05_Cinematography_And_Lights")
    scene.timeline_markers.clear()

    # ── SHOT 1 (f1..132 | 0.0–5.5 s): Curved Crawler & Properly Oriented Tracks Arrival ──
    cam1, tgt1 = _make_tracked_camera("Cam01_AbyssalArrival", lens_mm=32.0, fstop=3.4, col=col, parent=None)
    cx_1 = crawler_x_at_frame(1)
    cx_132 = crawler_x_at_frame(132)
    kf(cam1, 1, loc=(cx_1 - 5.40, -2.85, 0.72))
    kf(cam1, 75, loc=(crawler_x_at_frame(75) - 3.35, -3.15, 0.68))
    kf(cam1, 132, loc=(cx_132 - 1.55, -3.45, 0.92))
    kf(tgt1, 1, loc=(cx_1 - 1.60, -0.10, 0.62))
    kf(tgt1, 75, loc=(crawler_x_at_frame(75) - 1.55, 0.0, 0.56))
    kf(tgt1, 132, loc=(cx_132 - 0.55, 0.0, 0.78))
    set_interpolation(cam1)
    set_interpolation(tgt1)
    add_fcurve_noise(cam1, "location", strengths=(0.016, 0.016, 0.014), scale=28.0, seed=101)

    # ── SHOT 2 (f133..216 | 5.5–9.0 s): Flank Orbit -> Unmitigated Plume & Rear Dosing Module ──
    cam2, tgt2 = _make_tracked_camera("Cam02_PlumeAndModuleReveal", lens_mm=35.0, fstop=3.2, col=col, parent=crawler_root)
    kf(cam2, 133, loc=(-1.20, 4.15, 1.62))
    kf(cam2, 180, loc=(2.35, 3.65, 1.52))
    kf(cam2, 216, loc=(4.15, 2.55, 1.32))
    kf(tgt2, 133, loc=(0.45, 0.0, 1.05))
    kf(tgt2, 180, loc=(2.15, 0.0, 1.18))
    kf(tgt2, 216, loc=(1.95, 0.05, 0.92))
    set_interpolation(cam2)
    set_interpolation(tgt2)
    add_fcurve_noise(cam2, "location", strengths=(0.014, 0.014, 0.012), scale=30.0, seed=202)

    # ── SHOT 3 (f217..348 | 9.0–14.5 s): Fast 1–2–3 Release (Chitosan -> PAC -> Anionic PAM) ──
    cam3, tgt3 = _make_tracked_camera("Cam03_Sequential3Chemicals", lens_mm=34.0, fstop=3.0, col=col, parent=crawler_root)
    kf(cam3, 217, loc=(4.48, -1.78, 1.08))
    kf(cam3, 284, loc=(4.32, -1.48, 0.92))
    kf(cam3, 348, loc=(4.52, -1.82, 0.84))
    kf(tgt3, 217, loc=(2.15, -0.08, 0.56))
    kf(tgt3, 284, loc=(2.24, 0.02, 0.46))
    kf(tgt3, 348, loc=(2.32, 0.12, 0.42))
    set_interpolation(cam3)
    set_interpolation(tgt3)
    add_fcurve_noise(cam3, "location", strengths=(0.010, 0.010, 0.009), scale=32.0, seed=303)

    # ── SHOT 4 (f349..599 | 14.5–25.0 s): WORLD-SPACE Camera Following Sinking Macro-Floc! ──
    # Unparented from Crawler_Root so the crawler cleanly drives OUT of the left side of frame
    # while the camera stays intimately locked onto the sinking Chitosan -> PAC -> Anionic PAM flocs!
    slowmo_wx = crawler_x_at_frame(SLOWMO_START) + 2.75
    cam4, tgt4 = _make_tracked_camera("Cam04_SlowMoCoopFlocculation", lens_mm=44.0, fstop=3.2, col=col, parent=None)
    # Tracks smoothly downward in lockstep with the progressively sinking flocs!
    kf(cam4, SLOWMO_START, loc=(slowmo_wx + 1.55, -1.42, 1.08))
    kf(cam4, 425, loc=(slowmo_wx + 1.48, -1.28, 0.90))   # Chitosan micro-flocs gently sinking (z=0.70)
    kf(cam4, 498, loc=(slowmo_wx + 1.42, -1.16, 0.70))   # PAC dense clumps sinking steadily (z=0.48)
    kf(cam4, 550, loc=(slowmo_wx + 1.48, -1.22, 0.54))   # Anionic PAM macro-floc nearing seabed (z=0.28)
    kf(cam4, 599, loc=(slowmo_wx + 1.72, -1.46, 0.44))   # Touches down cleanly on seabed rut!
    kf(tgt4, SLOWMO_START, loc=(slowmo_wx, 0.0, 0.88))
    kf(tgt4, 425, loc=(slowmo_wx + 0.04, 0.0, 0.70))
    kf(tgt4, 498, loc=(slowmo_wx + 0.08, 0.0, 0.48))
    kf(tgt4, 550, loc=(slowmo_wx + 0.12, 0.0, 0.28))
    kf(tgt4, 599, loc=(slowmo_wx + 0.14, 0.0, 0.12))
    set_interpolation(cam4)
    set_interpolation(tgt4)
    add_fcurve_noise(cam4, "location", strengths=(0.008, 0.008, 0.006), scale=38.0, seed=404)

    # ── SHOT 5 (f600..720 | 25.0–30.0 s): Exact 25s Wide Zoom-Out Finale! ──
    # Smoothly pulls back & cranes up from the settled floc right ahead to reveal the clean seabed & crawler!
    cam5, tgt5 = _make_tracked_camera("Cam05_ClearWakeZoomOut", lens_mm=28.0, fstop=4.0, col=col, parent=None)
    cx_600 = crawler_x_at_frame(ZOOMOUT_START)
    cx_720 = crawler_x_at_frame(FRAME_END)
    kf(cam5, ZOOMOUT_START, loc=(slowmo_wx + 1.95, -1.68, 0.72))
    kf(cam5, 660, loc=(slowmo_wx + 3.25, -3.25, 2.25))
    kf(cam5, FRAME_END, loc=(slowmo_wx + 4.45, -4.55, 3.65))
    kf(tgt5, ZOOMOUT_START, loc=(slowmo_wx - 0.15, 0.0, 0.25))
    kf(tgt5, 660, loc=(0.5 * (slowmo_wx + cx_600), 0.0, 0.45))
    kf(tgt5, FRAME_END, loc=(0.5 * (slowmo_wx + cx_720) - 0.6, 0.0, 0.52))
    set_interpolation(cam5)
    set_interpolation(tgt5)
    add_fcurve_noise(cam5, "location", strengths=(0.015, 0.015, 0.012), scale=36.0, seed=505)

    _bind_camera_marker(scene, "Shot01_AbyssalArrival", 1, cam1)
    _bind_camera_marker(scene, "Shot02_PlumeAndDosingModule", 133, cam2)
    _bind_camera_marker(scene, "Shot03_Rapid3Chemicals", 217, cam3)
    _bind_camera_marker(scene, "Shot04_SlowMoCoopChemistry", SLOWMO_START, cam4)
    _bind_camera_marker(scene, "Shot05_ZoomOutFinale_25s", ZOOMOUT_START, cam5)
    scene.camera = cam1

    _build_abyssal_cinematic_fill_lights(col, crawler_root)
    _setup_world_and_compositor(scene)
    configure_render_engine(scene, engine=engine, res_x=res_x, res_y=res_y)

    return {"cameras": [cam1, cam2, cam3, cam4, cam5]}
