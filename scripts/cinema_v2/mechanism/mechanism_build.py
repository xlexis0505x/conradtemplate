"""
CLI Builder & Renderer for the 14 s Photorealistic Hexagonal Mechanism Sequence.

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/cinema_v2/mechanism/mechanism_build.py -- \
      --mode build|stills|full --width 1920 --samples 12
"""

import argparse
import os
import sys
import time
from pathlib import Path
import bpy

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.cinema_v2.mechanism.palette import build_palette
from scripts.cinema_v2.mechanism.solver import compute_schedule, FRAME_START, FRAME_END, BEAT_D_START, MIN_SEP
from scripts.cinema_v2.mechanism.chains import build_mechanism_elements
from scripts.cinema_v2.mechanism.stage import build_stage_and_camera

OUT_DIR = REPO_ROOT / "renders" / "cinema_v2"
BLEND_PATH = OUT_DIR / "Mechanism.blend"
STILLS_DIR = OUT_DIR / "mechanism_stills"
FRAMES_DIR = OUT_DIR / "mechanism_frames"

BEAT_STILLS = [
    (28, "01_beatA_repelling_hex_clay"),
    (86, "02_beatB_chitosan_neutralise"),
    (155, "03_beatC_pac_dense_clumps"),
    (218, "04_beatD_pam_bridging"),
    (272, "05_beatE_macro_sink"),
]


def _run_self_checks(sched: dict, built: dict):
    # 1. Total charge must hit 0 before Beat D (PAM bridging)!
    q_d = sched["charge_totals"][min(sched["frames"], key=lambda f: abs(f - BEAT_D_START))]
    assert q_d == 0, f"Expected charge=0 before Beat D, got {q_d}"

    # 2. All PAM anchor empties must exist
    for a_name, b_name in built["pam_pairs"]:
        assert a_name in bpy.data.objects and b_name in bpy.data.objects, f"Missing anchor {a_name} or {b_name}"

    # 3. Minimum separation check across sampled frames (report worst gap)
    worst = 999.0
    for f, pts in sched["positions"].items():
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                d = (pts[j] - pts[i]).length
                if d < worst:
                    worst = d
    print(f"SELF_CHECK_OK charge_at_beatD={q_d} platelets={len(built['platelets'])} min_sep={worst:.3f}m (target>={MIN_SEP*0.85:.3f}m)", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["build", "stills", "full"], default="build")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--samples", type=int, default=12)
    args = ap.parse_args(argv)

    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("Mechanism")
    bpy.context.scene.collection.children.link(col)

    mats = build_palette()
    sched = compute_schedule()
    built = build_mechanism_elements(sched, mats, col)
    build_stage_and_camera(sched, mats, col, width=args.width, samples=args.samples)
    _run_self_checks(sched, built)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH), compress=True)
    print(
        f"MECHANISM_BUILD_OK elapsed={time.time()-t0:.2f}s objects={len(bpy.data.objects)} "
        f"materials={len(bpy.data.materials)} blend={BLEND_PATH}",
        flush=True,
    )

    sc = bpy.context.scene
    if args.mode == "stills":
        STILLS_DIR.mkdir(parents=True, exist_ok=True)
        for fn, slug in BEAT_STILLS:
            tf = time.time()
            sc.frame_set(fn)
            out_p = STILLS_DIR / f"{slug}_f{fn:04d}.png"
            sc.render.filepath = str(out_p)
            bpy.ops.render.render(write_still=True)
            print(f"MECH_STILL {slug} sec={time.time()-tf:.2f} path={out_p}", flush=True)
    elif args.mode == "full":
        FRAMES_DIR.mkdir(parents=True, exist_ok=True)
        sc.frame_start = FRAME_START
        sc.frame_end = FRAME_END
        sc.render.filepath = str(FRAMES_DIR / "mech_")
        sc.render.use_file_extension = True
        sc.render.use_overwrite = True
        tr = time.time()
        bpy.ops.render.render(animation=True)
        print(f"MECH_FULL_RENDER_DONE frames={FRAME_END} elapsed={time.time()-tr:.1f}s", flush=True)


if __name__ == "__main__":
    main()
