"""
MTRX Animation Studio - Representative Production Workload Benchmark
Tests a 30-second representative scene assembly:
  - 1080x1920 vertical format, 30 FPS
  - Dynamic Ken Burns zoompan filter
  - Layered PNG character cutout overlay
  - Burned ASS subtitle styling with drop-shadows
  - AAC stereo audio track
Compares:
  1. Software libx264 (preset: fast)
  2. Intel QuickSync h264_qsv
"""

import os
import time
import subprocess
from pathlib import Path

FFMPEG = r"C:\Users\maran\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
BENCH_DIR = Path("mtrx-animation-studio/storage/temp/benchmark_representative")
BENCH_DIR.mkdir(parents=True, exist_ok=True)

BG_IMG = BENCH_DIR / "bg_plate.png"
CHAR_IMG = BENCH_DIR / "char_cutout.png"
ASS_SUB = BENCH_DIR / "subtitles.ass"

def prepare_assets():
    from PIL import Image, ImageDraw
    # 1. 1080x1920 Background plate
    bg = Image.new("RGBA", (1080, 1920), (30, 41, 59, 255))
    draw = ImageDraw.Draw(bg)
    draw.rectangle([(100, 200), (980, 1720)], fill=(45, 55, 72, 255))
    bg.save(BG_IMG, "PNG")

    # 2. Transparent Character Cutout (540x960)
    char = Image.new("RGBA", (540, 960), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(char)
    c_draw.polygon([(180, 500), (140, 850), (400, 850), (360, 500)], fill=(79, 70, 229, 255))
    c_draw.ellipse([(200, 300), (340, 480)], fill=(251, 211, 141, 255))
    char.save(CHAR_IMG, "PNG")

    # 3. Styled ASS Subtitles
    ass_content = """[Script Info]
Title: MTRX Representative Subtitle
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,52,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,40,40,240,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:10.00,Default,,0,0,0,,வணக்கம்! சோழப் பேரரசின் வரலாற்றுத் தொடர்.
Dialogue: 0,0:00:10.00,0:00:20.00,Default,,0,0,0,,Welcome to the epic saga of the Chola Empire.
Dialogue: 0,0:00:20.00,0:00:30.00,Default,,0,0,0,,அடுத்த காட்சி விரைவில் தொடங்கும்.
"""
    with open(ASS_SUB, "w", encoding="utf-8") as f:
        f.write(ass_content)

def run_benchmark(duration_sec=30):
    prepare_assets()
    ass_path_escaped = str(ASS_SUB).replace("\\", "/").replace(":", "\\:")
    
    # Filter graph: Ken burns zoompan on background, overlay character cutout at (270, 960), burn ASS subtitles
    filter_complex = (
        f"[0:v]zoompan=z='min(zoom+0.0008,1.2)':d={duration_sec*30}:s=1080x1920:fps=30[bg];"
        f"[bg][1:v]overlay=270:960[comp];"
        f"[comp]subtitles='{ass_path_escaped}'[v]"
    )

    out_x264 = BENCH_DIR / f"bench_{duration_sec}s_x264.mp4"
    out_qsv = BENCH_DIR / f"bench_{duration_sec}s_qsv.mp4"

    # Test 1: libx264 fast
    print(f"\n--- Running {duration_sec}s Representative Benchmark with libx264 (preset: fast) ---")
    cmd_x264 = [
        FFMPEG, "-y",
        "-loop", "1", "-i", str(BG_IMG),
        "-loop", "1", "-i", str(CHAR_IMG),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-t", str(duration_sec),
        str(out_x264)
    ]
    t0 = time.time()
    subprocess.run(cmd_x264, capture_output=True, check=True)
    t_x264 = time.time() - t0
    spd_x264 = duration_sec / t_x264
    print(f"libx264 Result: {t_x264:.2f} seconds ({spd_x264:.2f}x real-time speed)")

    # Test 2: h264_qsv
    print(f"\n--- Running {duration_sec}s Representative Benchmark with h264_qsv (QuickSync) ---")
    cmd_qsv = [
        FFMPEG, "-y",
        "-loop", "1", "-i", str(BG_IMG),
        "-loop", "1", "-i", str(CHAR_IMG),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "2:a",
        "-c:v", "h264_qsv", "-pix_fmt", "nv12",
        "-c:a", "aac", "-b:a", "192k",
        "-t", str(duration_sec),
        str(out_qsv)
    ]
    t0 = time.time()
    subprocess.run(cmd_qsv, capture_output=True, check=True)
    t_qsv = time.time() - t0
    spd_qsv = duration_sec / t_qsv
    print(f"h264_qsv Result: {t_qsv:.2f} seconds ({spd_qsv:.2f}x real-time speed)")

    print("\n" + "=" * 60)
    print("REPRESENTATIVE PRODUCTION WORKLOAD SUMMARY:")
    print(f"  Duration: {duration_sec} seconds (1080x1920 @ 30fps + zoompan + overlay + ASS subtitles)")
    print(f"  libx264 (CPU fast):   {t_x264:.2f} s  ({spd_x264:.2f}x speed)")
    print(f"  h264_qsv (QuickSync): {t_qsv:.2f} s  ({spd_qsv:.2f}x speed)")
    if spd_x264 > spd_qsv:
        print("  DECISION: Setting libx264 (preset: fast) as the PRIMARY production encoder.")
        print("            QSV is designated as an optional low-power / battery-saving mode.")
    else:
        print("  DECISION: Setting h264_qsv as primary encoder.")
    print("=" * 60)

if __name__ == "__main__":
    run_benchmark(30)
