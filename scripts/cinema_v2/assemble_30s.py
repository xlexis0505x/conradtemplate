"""
Assemble the Final 30.0 s (720 f @ 24 fps, 1920x1080) Film with Crisp Small English Labels
and Matching Jar Cut-Ins, Reusing Delivered Clips 01, 02, and 04 Untouched.

Outputs:
  renders/cinema_v2/abyssal_containment_30s_1080p.mp4
  renders/cinema_v2/abyssal_containment_30s_1080p_prores.mov
  ~/Desktop/abyssal_containment_30s_1080p.mp4
"""

import os
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
DELIV = Path("/Users/williamy./Downloads/交付")
CLIP_01 = DELIV / "剪辑素材" / "01_海底采集.mp4"
CLIP_02 = DELIV / "剪辑素材" / "02_三剂投放.mp4"
CLIP_04 = DELIV / "剪辑素材" / "04_沉降尾迹.mp4"
JAR_MP4 = DELIV / "三罐喷射_黑底无字版.mp4"

OUT_DIR = REPO_ROOT / "renders" / "cinema_v2"
MECH_FRAMES = OUT_DIR / "mechanism_frames"
SEG_DIR = OUT_DIR / "segments"
OVL_DIR = OUT_DIR / "overlays"
FINAL_MP4 = OUT_DIR / "abyssal_containment_30s_1080p.mp4"
FINAL_MOV = OUT_DIR / "abyssal_containment_30s_1080p_prores.mov"
DESKTOP_MP4 = Path("/Users/williamy./Desktop/abyssal_containment_30s_1080p.mp4")

FFMPEG = "/Users/williamy./anaconda3/bin/ffmpeg"
W, H, FPS = 1920, 1080, 24


def _load_font(size: int, bold: bool = False):
    candidates = (
        ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/HelveticaNeue.ttc"]
        if bold
        else ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def make_label_png(slug: str, kicker: str, subtitle: str, accent_rgb: tuple) -> Path:
    """Create a sleek, minimal, semi-transparent lower-left film caption PNG (1920x1080 RGBA)."""
    OVL_DIR.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_kick = _load_font(22, bold=True)
    f_sub = _load_font(26, bold=False)

    # Measure text width so backing bar hugs tightly and tastefully
    kw = draw.textbbox((0, 0), kicker, font=f_kick)[2]
    sw = draw.textbbox((0, 0), subtitle, font=f_sub)[2]
    box_w = max(kw, sw) + 52
    x0, y0 = 72, H - 150
    box_h = 84

    # Soft dark glass backing + crisp vertical accent rule
    draw.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=6, fill=(4, 10, 18, 168))
    draw.rectangle([x0, y0 + 10, x0 + 4, y0 + box_h - 10], fill=(*accent_rgb, 245))
    draw.text((x0 + 22, y0 + 14), kicker, font=f_kick, fill=(*accent_rgb, 255))
    draw.text((x0 + 22, y0 + 43), subtitle, font=f_sub, fill=(238, 244, 248, 245))

    out = OVL_DIR / f"{slug}.png"
    img.save(out)
    return out


def run(cmd):
    subprocess.run(cmd, check=True)


def encode_video_seg(src: Path, start_s: float, n_frames: int, out: Path, label_png: Path = None):
    dur = n_frames / float(FPS)
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-ss", f"{start_s:.4f}", "-i", str(src)]
    if label_png:
        cmd += ["-i", str(label_png), "-filter_complex", "[0:v]scale=1920:1080,fps=24[v0];[v0][1:v]overlay=0:0:format=auto"]
    else:
        cmd += ["-vf", "scale=1920:1080,fps=24"]
    cmd += ["-frames:v", str(n_frames), "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", str(out)]
    run(cmd)


def encode_mech_seg(start_f: int, n_frames: int, out: Path, label_png: Path):
    cmd = [
        FFMPEG, "-y", "-loglevel", "error",
        "-framerate", str(FPS),
        "-start_number", str(start_f),
        "-i", str(MECH_FRAMES / "mech_%04d.png"),
        "-i", str(label_png),
        "-filter_complex", "[0:v]scale=1920:1080[v0];[v0][1:v]overlay=0:0:format=auto",
        "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
        str(out),
    ]
    run(cmd)


def main():
    SEG_DIR.mkdir(parents=True, exist_ok=True)
    CYAN = (38, 198, 255)
    AMBER = (255, 160, 42)
    PEARL = (224, 236, 240)
    CORAL = (255, 96, 78)
    ICE = (135, 206, 235)

    # Small crisp English film labels matching exact Dec 20 lab report terminology
    lbl_s1 = make_label_png("s1_collector", "DEEP-SEA MINING PLUME", "Collector wakes suspend fine kaolin clay", ICE)
    lbl_s2_a = make_label_png("s2_dosing", "THREE-STAGE SOURCE DOSING", "01 Chitosan  ·  02 PAC  ·  03 Anionic PAM", ICE)

    lbl_a = make_label_png("beat_a", "PROBLEM  ·  ELECTROSTATIC REPULSION", "Negatively charged clay platelets (−) repel each other", CORAL)
    lbl_j1 = make_label_png("jar_01", "01  ·  CHITOSAN (0.5%)", "Bio-based coagulant & charge-neutralisation aid", CYAN)
    lbl_b = make_label_png("beat_b", "01  ·  CHITOSAN", "Cationic chains (+) cancel − sites → small micro-flocs", CYAN)
    lbl_j2 = make_label_png("jar_02", "02  ·  PAC (10 mg/mL)", "Polyaluminum chloride inorganic coagulant", AMBER)
    lbl_c = make_label_png("beat_c", "02  ·  PAC COAGULANT", "+++ ions cancel remaining charge → dense micro-clumps", AMBER)
    lbl_j3 = make_label_png("jar_03", "03  ·  ANIONIC PAM (25 mg/mL)", "Long-chain polymeric bridging flocculant", PEARL)
    lbl_d = make_label_png("beat_d", "03  ·  ANIONIC PAM", "Long polymer chains bridge clumps into one macro-floc", PEARL)
    lbl_e = make_label_png("beat_e", "RAPID SEDIMENTATION", "Compacted macro-floc expels pore water & sinks fast", ICE)
    lbl_s4 = make_label_png("s4_finale", "CONTAINED AT SOURCE", "Settled sediment stays within the mining track", ICE)

    # Build exact 30.000 s (720 frames @ 24 fps) segment list:
    segs = [
        ("01_collector.mp4", lambda p: encode_video_seg(CLIP_01, 0.0, 120, p, lbl_s1)),        # 0.00 - 5.00 s
        ("02_dosing.mp4",    lambda p: encode_video_seg(CLIP_02, 0.0, 144, p, lbl_s2_a)),      # 5.00 - 11.00 s
        ("03_beat_a.mp4",    lambda p: encode_mech_seg(1, 53, p, lbl_a)),                      # 11.00 - 13.21 s
        ("04_jar_01.mp4",    lambda p: encode_video_seg(JAR_MP4, 1.20, 17, p, lbl_j1)),        # 13.21 - 13.92 s
        ("05_beat_b.mp4",    lambda p: encode_mech_seg(54, 67, p, lbl_b)),                     # 13.92 - 16.71 s
        ("06_jar_02.mp4",    lambda p: encode_video_seg(JAR_MP4, 3.90, 17, p, lbl_j2)),        # 16.71 - 17.42 s
        ("07_beat_c.mp4",    lambda p: encode_mech_seg(121, 65, p, lbl_c)),                    # 17.42 - 20.13 s
        ("08_jar_03.mp4",    lambda p: encode_video_seg(JAR_MP4, 6.60, 17, p, lbl_j3)),        # 20.13 - 20.83 s
        ("09_beat_d.mp4",    lambda p: encode_mech_seg(186, 62, p, lbl_d)),                    # 20.83 - 23.42 s
        ("10_beat_e.mp4",    lambda p: encode_mech_seg(248, 38, p, lbl_e)),                    # 23.42 - 25.00 s
        ("11_finale.mp4",    lambda p: encode_video_seg(CLIP_04, 0.0, 120, p, lbl_s4)),        # 25.00 - 30.00 s
    ]

    concat_txt = SEG_DIR / "concat.txt"
    lines = []
    for name, fn in segs:
        p = SEG_DIR / name
        print(f"Encoding segment {name}...", flush=True)
        fn(p)
        lines.append(f"file '{p.resolve()}'")
    concat_txt.write_text("\n".join(lines) + "\n")

    # Concat cleanly into final 1080p H.264 MP4 + ProRes 422 HQ MOV
    run([
        FFMPEG, "-y", "-loglevel", "warning",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(FINAL_MP4),
    ])
    run([
        FFMPEG, "-y", "-loglevel", "warning",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le",
        str(FINAL_MOV),
    ])
    shutil.copy2(FINAL_MP4, DESKTOP_MP4)
    print(f"FINAL_30S_EXPORT_OK mp4={FINAL_MP4} ({FINAL_MP4.stat().st_size/1e6:.1f} MB) mov={FINAL_MOV.stat().st_size/1e6:.1f} MB desktop={DESKTOP_MP4}", flush=True)


if __name__ == "__main__":
    main()
