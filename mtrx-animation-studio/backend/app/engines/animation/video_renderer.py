"""
MTRX Animation Studio - FFmpeg Video Rendering Pipeline
Renders 1080x1920 vertical 9:16 MP4 (30 FPS) with dynamic camera zoompan motions,
burned ASS subtitles (Tamil/English), and AAC audio.
Hardware acceleration via Intel QuickSync (h264_qsv) with seamless CPU (libx264 fast) fallback.
"""

import hashlib
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional

from app.config import settings
from app.utils.media_probe import probe_media

logger = logging.getLogger(__name__)


def escape_ffmpeg_filter_path(path_str: str) -> str:
    """Escapes Windows path for FFmpeg filter syntax (e.g. C:/path -> C\\:/path)."""
    clean_p = str(Path(path_str).resolve()).replace("\\", "/")
    if len(clean_p) > 1 and clean_p[1] == ":":
        drive = clean_p[0]
        rest = clean_p[2:]
        return f"{drive}\\:{rest}"
    return clean_p


class VideoRenderer:
    """Orchestrates FFmpeg vertical video rendering with QuickSync and CPU fallback."""

    def __init__(
        self,
        primary_encoder: str = settings.DEFAULT_VIDEO_ENCODER,
        fallback_encoder: str = settings.FALLBACK_VIDEO_ENCODER,
    ):
        self.primary_encoder = primary_encoder
        self.fallback_encoder = fallback_encoder
        self.ffmpeg_bin = settings.FFMPEG_BINARY_PATH

    def _render_single_scene_clip(
        self,
        image_path: str,
        duration_seconds: float,
        camera_motion: str,
        output_clip_path: str,
        fps: int = 30,
    ):
        """Renders an individual scene image into a video clip with dynamic camera motion."""
        frames = max(30, int(duration_seconds * fps))
        
        # Build zoompan filter
        if camera_motion == "zoom_in":
            zoom_filter = f"zoompan=z='min(zoom+0.0015,1.20)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps={fps}"
        elif camera_motion == "zoom_out":
            zoom_filter = f"zoompan=z='max(1.20-0.0015*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps={fps}"
        elif camera_motion == "pan_left":
            zoom_filter = f"zoompan=z=1.15:x='max(0,(iw-iw/zoom)*(1-on/{frames}))':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps={fps}"
        elif camera_motion == "pan_right":
            zoom_filter = f"zoompan=z=1.15:x='min(iw-iw/zoom,(iw-iw/zoom)*(on/{frames}))':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps={fps}"
        else:  # static
            zoom_filter = f"zoompan=z=1.0:x=0:y=0:d={frames}:s=1080x1920:fps={fps}"

        cmd = [
            self.ffmpeg_bin,
            "-y",
            "-loop", "1",
            "-i", str(Path(image_path).resolve()),
            "-vf", f"{zoom_filter},format=yuv420p",
            "-t", f"{duration_seconds:.3f}",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p",
            str(Path(output_clip_path).resolve()),
        ]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            logger.error(f"Failed to render scene clip: {res.stderr}")
            raise RuntimeError(f"FFmpeg scene render failed: {res.stderr}")

    def render_episode(
        self,
        scene_renders: List[Dict[str, Any]],
        audio_path: str,
        subtitle_path: Optional[str],
        output_video_path: str,
    ) -> Dict[str, Any]:
        """
        Renders complete episode video:
        1. Assembles scene clips.
        2. Concatenates video.
        3. Burns ASS subtitles.
        4. Merges audio track.
        5. Encodes with h264_qsv (falling back to libx264 fast).
        """
        out_p = Path(output_video_path).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        temp_dir = Path(tempfile.mkdtemp(prefix="mtrx_render_"))

        try:
            # 1. Render each scene clip with motion
            concat_list_file = temp_dir / "concat_list.txt"
            clip_paths = []

            with open(concat_list_file, "w", encoding="utf-8") as f_list:
                for idx, scene in enumerate(scene_renders):
                    clip_file = temp_dir / f"clip_{idx:03d}.mp4"
                    self._render_single_scene_clip(
                        image_path=scene["image_path"],
                        duration_seconds=scene["duration_seconds"],
                        camera_motion=scene.get("camera_motion", "zoom_in"),
                        output_clip_path=str(clip_file),
                    )
                    clip_paths.append(clip_file)
                    # Write to concat list (use forward slashes)
                    f_list.write(f"file '{clip_file.as_posix()}'\n")

            # 2. Prepare filter and encoding arguments
            vf_filters = []
            if subtitle_path and Path(subtitle_path).exists():
                escaped_sub = escape_ffmpeg_filter_path(subtitle_path)
                vf_filters.append(f"subtitles='{escaped_sub}'")

            vf_arg = ",".join(vf_filters) if vf_filters else "null"

            # Try primary encoder (h264_qsv) first, then fallback (libx264)
            encoders_to_try = [self.primary_encoder, self.fallback_encoder]
            used_encoder = None
            render_success = False
            last_error = ""

            for enc in encoders_to_try:
                cmd = [
                    self.ffmpeg_bin,
                    "-y",
                    "-f", "concat",
                    "-safe", "0",
                    "-i", str(concat_list_file.resolve()),
                    "-i", str(Path(audio_path).resolve()),
                ]

                if enc == "h264_qsv":
                    cmd.extend([
                        "-vf", f"{vf_arg},format=nv12",
                        "-c:v", "h264_qsv",
                        "-preset", "fast",
                        "-b:v", "4500k",
                        "-maxrate", "6000k",
                        "-bufsize", "9000k",
                        "-pix_fmt", "nv12",
                    ])
                else:
                    cmd.extend([
                        "-vf", f"{vf_arg},format=yuv420p",
                        "-c:v", "libx264",
                        "-preset", "fast",
                        "-crf", "20",
                        "-profile:v", "high",
                        "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart",
                    ])

                cmd.extend([
                    "-c:a", "aac",
                    "-b:a", "192k",
                    "-ar", "44100",
                    "-shortest",
                    str(out_p),
                ])

                logger.info(f"Rendering episode with encoder {enc}...")
                run_res = subprocess.run(cmd, capture_output=True, text=True)
                if run_res.returncode == 0 and out_p.exists() and out_p.stat().st_size > 1000:
                    render_success = True
                    used_encoder = enc
                    break
                else:
                    last_error = run_res.stderr
                    logger.warning(f"Encoder {enc} failed: {last_error[:300]}. Attempting fallback...")

            if not render_success:
                raise RuntimeError(f"Episode video render failed across all encoders: {last_error}")

            # 3. Calculate SHA-256 and probe final file
            sha256_hash = hashlib.sha256()
            with open(out_p, "rb") as f:
                while chunk := f.read(65536):
                    sha256_hash.update(chunk)
            file_hash = sha256_hash.hexdigest()

            probe = probe_media(str(out_p))

            return {
                "file_path": str(out_p),
                "file_hash": file_hash,
                "duration_seconds": probe["duration_seconds"],
                "file_size_bytes": probe["size_bytes"],
                "width": probe["width"],
                "height": probe["height"],
                "fps": probe["fps"],
                "encoder_used": used_encoder,
            }

        finally:
            # Clean up temp clips
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
