"""
MTRX Animation Studio - Media Probe Utility
Uses ffprobe to extract reliable duration, resolution, codec, and audio channels.
"""

import json
import logging
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional
from app.config import settings

logger = logging.getLogger(__name__)


def probe_media(file_path: str) -> Dict[str, Any]:
    """Inspects an audio or video file with ffprobe and returns metadata."""
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Media file not found: {file_path}")

    ffprobe_bin = settings.FFPROBE_BINARY_PATH
    cmd = [
        ffprobe_bin,
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(p)
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        
        format_info = data.get("format", {})
        duration = float(format_info.get("duration", 0.0))
        size_bytes = int(format_info.get("size", 0))

        video_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
        audio_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)

        width = int(video_stream.get("width", 0)) if video_stream else None
        height = int(video_stream.get("height", 0)) if video_stream else None
        video_codec = video_stream.get("codec_name") if video_stream else None

        fps = 0.0
        if video_stream and "r_frame_rate" in video_stream:
            num, denom = video_stream["r_frame_rate"].split("/")
            fps = float(num) / float(denom) if float(denom) > 0 else 0.0

        sample_rate = int(audio_stream.get("sample_rate", 0)) if audio_stream else None
        channels = int(audio_stream.get("channels", 0)) if audio_stream else None
        audio_codec = audio_stream.get("codec_name") if audio_stream else None

        return {
            "path": str(p),
            "duration_seconds": duration,
            "size_bytes": size_bytes,
            "width": width,
            "height": height,
            "fps": fps,
            "video_codec": video_codec,
            "audio_codec": audio_codec,
            "sample_rate": sample_rate,
            "channels": channels,
        }
    except Exception as e:
        logger.error(f"ffprobe failed on {file_path}: {e}")
        raise RuntimeError(f"Failed to probe media: {e}")
