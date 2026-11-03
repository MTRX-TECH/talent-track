"""
MTRX Animation Studio - Imported Audio Adapter
Handles user-uploaded audio files (.mp3, .wav) with duration and audio normalization.
"""

import logging
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional

from app.config import settings
from app.engines.voice.base import BaseVoiceAdapter
from app.utils.media_probe import probe_media

logger = logging.getLogger(__name__)


class ImportedAudioAdapter(BaseVoiceAdapter):
    """Adapter for importing human voiceover tracks."""

    def import_file(self, input_path: str, output_path: str) -> Dict[str, Any]:
        """Normalizes and copies an imported audio file to output_path."""
        in_p = Path(input_path)
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        if not in_p.exists():
            raise FileNotFoundError(f"Source audio file not found: {input_path}")

        # Transcode/normalize audio to 48kHz stereo AAC or standard 24kHz WAV
        cmd = [
            settings.FFMPEG_BINARY_PATH,
            "-y",
            "-i", str(in_p),
            "-ar", "24000",
            "-ac", "1",
            str(out_p)
        ]
        subprocess.run(cmd, capture_output=True, check=True)

        probe = probe_media(str(out_p))
        return {
            "output_path": str(out_p),
            "duration_seconds": probe["duration_seconds"],
            "sample_rate": probe["sample_rate"],
            "channels": probe["channels"],
            "degraded": False,
            "degraded_reason": None,
        }

    def synthesize_narration(
        self,
        text: str,
        language: str,
        output_path: str,
        voice_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        raise NotImplementedError("ImportedAudioAdapter requires an existing audio file via import_file.")
