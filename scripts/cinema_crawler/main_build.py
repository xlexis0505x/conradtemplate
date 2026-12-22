"""
Master CLI Orchestrator for the 30-Second Deep-Sea Mining Crawler & Rapid Bio-Flocculation Film.

Usage (Headless Blender 5.3):
  /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/cinema_crawler/main_build.py -- \
      --mode build|stills|animatic|full \
      --engine eevee|cycles \
      --res 1920x1080
"""

import argparse
import os
import subprocess
import sys
import time
import bpy

# Ensure repo root is on sys.path so `import scripts.cinema_crawler` resolves cleanly inside Blender
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from scripts.cinema_crawler import FPS, FRAME_START, FRAME_END
from scripts.cinema_crawler.utils import clear_entire_scene
from scripts.cinema_crawler.materials import build_material_library
from scripts.cinema_crawler.crawler import build_hero_mining_crawler
from scripts.cinema_crawler.dosing_module import build_hero_dosing_module
from scripts.cinema_crawler.environment import build_abyssal_environment
from scripts.cinema_crawler.flocculation_fx import build_plume_and_flocculation_fx
from scripts.cinema_crawler.cinematography import (
    build_cinematography_and_render_setup,
    configure_render_engine,
)

OUT_DIR = os.path.join(REPO_ROOT, "renders", "cinema_crawler")
BLEND_PATH = os.path.join(OUT_DIR, "abyssal_crawler_30s_master.blend")
STILLS_DIR = os.path.join(OUT_DIR, "stills")
FRAMES_DIR = os.path.join(OUT_DIR, "frames_30s")
MP4_PATH = os.path.join(OUT_DIR, "abyssal_crawler_promo_30s.mp4")
MOV_PATH = os.path.join(OUT_DIR, "abyssal_crawler_promo_30s_prores.mov")

# 9 Hero Diagnostic & Storyboard Keyframes spanning ALL 5 shots, Chitosan/PAC/PAM & Slow-Mo Phases!
HERO_STILL_FRAMES = [
    (48, "01_shot1_curved_crawler_tracks_fix"),
    (198, "02_shot2_dosing_module_adcp_lock"),
    (242, "03_shot3_chem01_chitosan_cyan"),
    (284, "04_shot3_chem02_pac_amber"),
    (326, "05_shot3_chem03_anionic_pam_aqua"),
    (405, "06_shot4_slowmo_chitosan_microflocs"),
    (480, "07_shot4_slowmo_pac_dense_clumps"),
    (542, "08_shot4_slowmo_pam_macro_bridge"),
    (665, "09_shot5_zoomout_25s_finale"),
]


def _active_camera_for_frame(scene, frame: int):
    """Select active camera from timeline markers (ensures still renders match multi-cam playback)."""
    best_marker = None
    for m in scene.timeline_markers:
        if m.camera and m.frame <= frame:
            if best_marker is None or m.frame > best_marker.frame:
                best_marker = m
    if best_marker and best_marker.camera:
        scene.camera = best_marker.camera


def encode_videos_with_ffmpeg(frames_dir: str, mp4_out: str, mov_out: str = None, fps: int = FPS):
    """Encode rendered PNG frame sequence into high-bitrate H.264 MP4 (and optional ProRes 422 MOV)."""
    ffmpeg_bin = "/Users/williamy./anaconda3/bin/ffmpeg"
    if not os.path.exists(ffmpeg_bin):
        ffmpeg_bin = "ffmpeg"

    pattern = os.path.join(frames_dir, "frame_%04d.png")
    cmd_mp4 = [
        ffmpeg_bin,
        "-y",
        "-framerate",
        str(fps),
        "-start_number",
        str(FRAME_START),
        "-i",
        pattern,
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        mp4_out,
    ]
    print("Running FFmpeg MP4 encode:", " ".join(cmd_mp4), flush=True)
    subprocess.run(cmd_mp4, check=True)

    if mov_out:
        cmd_mov = [
            ffmpeg_bin,
            "-y",
            "-framerate",
            str(fps),
            "-start_number",
            str(FRAME_START),
            "-i",
            pattern,
            "-c:v",
            "prores_ks",
            "-profile:v",
            "3",
            "-pix_fmt",
            "yuv422p10le",
            mov_out,
        ]
        print("Running FFmpeg ProRes 422 HQ encode:", " ".join(cmd_mov), flush=True)
        subprocess.run(cmd_mov, check=True)


def build_complete_scene(engine: str = "eevee", res_x: int = 1920, res_y: int = 1080):
    t0 = time.time()
    clear_entire_scene()

    mats = build_material_library()
    # Create hidden prototypes collection first so crawler & environment share it cleanly
    from scripts.cinema_crawler.utils import get_or_create_collection

    proto_col = get_or_create_collection("99_Hidden_Prototypes", hide_render=True)
    crawler = build_hero_mining_crawler(mats, proto_col)
    dosing = build_hero_dosing_module(crawler["root"], mats)
    env = build_abyssal_environment(crawler["root"], mats)
    fx = build_plume_and_flocculation_fx(
        crawler["root"], dosing["nozzle_local_coords"], env["proto_collection"], mats
    )
    cinema = build_cinematography_and_render_setup(
        crawler["root"], engine=engine, res_x=res_x, res_y=res_y
    )

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.filepath = os.path.join(FRAMES_DIR, "frame_")
    scene.render.use_file_extension = True
    scene.render.use_overwrite = True
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    dt = time.time() - t0
    print(
        f"SCENE_BUILD_OK elapsed={dt:.2f}s objects={len(bpy.data.objects)} "
        f"materials={len(bpy.data.materials)} blend={BLEND_PATH}",
        flush=True,
    )
    return {"crawler": crawler, "dosing": dosing, "env": env, "fx": fx, "cinema": cinema}


def parse_cli_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["build", "stills", "animatic", "full"], default="build")
    parser.add_argument("--engine", choices=["eevee", "cycles"], default="eevee")
    parser.add_argument("--res", default="1920x1080")
    parser.add_argument("--start", type=int, default=FRAME_START)
    parser.add_argument("--end", type=int, default=FRAME_END)
    parser.add_argument("--prores", action="store_true")
    return parser.parse_args(argv)


def main():
    args = parse_cli_args()
    res_x, res_y = [int(v) for v in args.res.lower().split("x")]

    build_complete_scene(engine=args.engine, res_x=res_x, res_y=res_y)
    scene = bpy.context.scene

    if args.mode == "stills":
        os.makedirs(STILLS_DIR, exist_ok=True)
        for f_num, slug in HERO_STILL_FRAMES:
            t_f = time.time()
            _active_camera_for_frame(scene, f_num)
            scene.frame_set(f_num)
            out_png = os.path.join(STILLS_DIR, f"{slug}_f{f_num:04d}_{args.engine}.png")
            scene.render.filepath = out_png
            bpy.ops.render.render(write_still=True)
            print(f"STILL_RENDERED frame={f_num} engine={args.engine} sec={time.time() - t_f:.2f} path={out_png}", flush=True)

    elif args.mode in ("animatic", "full"):
        if args.mode == "animatic":
            configure_render_engine(scene, engine="eevee", res_x=1280, res_y=720, motion_blur=False)
            scene.eevee.taa_render_samples = 16
            target_dir = os.path.join(OUT_DIR, "frames_animatic")
            mp4_target = os.path.join(OUT_DIR, "abyssal_crawler_animatic_30s.mp4")
            mov_target = None
        else:
            target_dir = FRAMES_DIR
            mp4_target = MP4_PATH
            mov_target = MOV_PATH if args.prores else None

        os.makedirs(target_dir, exist_ok=True)
        scene.frame_start = args.start
        scene.frame_end = args.end
        scene.render.filepath = os.path.join(target_dir, "frame_")
        scene.render.use_file_extension = True
        scene.render.use_overwrite = True

        t_r = time.time()
        print(
            f"STARTING_ANIMATION_RENDER mode={args.mode} engine={args.engine} "
            f"frames={args.start}..{args.end} res={scene.render.resolution_x}x{scene.render.resolution_y}",
            flush=True,
        )
        # Native animation=True keeps Metal GPU pipeline & shaders hot in VRAM and honors Timeline Camera Markers!
        bpy.ops.render.render(animation=True)
        print(f"ANIMATION_FRAMES_DONE elapsed={time.time() - t_r:.1f}s", flush=True)

        if args.start == FRAME_START and args.end == FRAME_END:
            encode_videos_with_ffmpeg(target_dir, mp4_target, mov_target, fps=FPS)
            print(f"VIDEO_EXPORT_COMPLETE mp4={mp4_target}", flush=True)


if __name__ == "__main__":
    main()
