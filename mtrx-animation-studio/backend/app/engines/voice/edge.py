"""
MTRX Animation Studio - Edge TTS Voice Adapter (Opt-in Online Neural TTS)
Provides high-fidelity neural voices for English and Tamil via edge-tts.
"""

import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, Optional

from app.config import settings
from app.engines.voice.base import BaseVoiceAdapter
from app.utils.media_probe import probe_media

logger = logging.getLogger(__name__)


class EdgeTTSAdapter(BaseVoiceAdapter):
    """Neural TTS using edge-tts."""

    def __init__(self):
        self.default_ta_voice = settings.TAMIL_VOICE or "ta-IN-PallaviNeural"
        self.default_en_voice = settings.ENGLISH_VOICE or "en-US-ChristopherNeural"

    def synthesize_narration(
        self,
        text: str,
        language: str,
        output_path: str,
        voice_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        if not voice_name:
            voice_name = self.default_ta_voice if language == "ta" else self.default_en_voice

        temp_mp3 = out_p.with_suffix(".mp3")

        async def _run_edge():
            import edge_tts
            communicate = edge_tts.Communicate(text, voice_name)
            await communicate.save(str(temp_mp3))

        try:
            asyncio.run(_run_edge())

            # Convert to standard WAV format via ffmpeg
            import subprocess
            cmd = [
                settings.FFMPEG_BINARY_PATH,
                "-y",
                "-i", str(temp_mp3),
                "-ac", "1",
                "-ar", "24000",
                str(out_p)
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            if temp_mp3.exists():
                temp_mp3.unlink()

            probe = probe_media(str(out_p))
            return {
                "output_path": str(out_p),
                "duration_seconds": probe["duration_seconds"],
                "sample_rate": probe["sample_rate"],
                "channels": probe["channels"],
                "degraded": False,
                "degraded_reason": None,
            }
        except Exception as e:
            logger.error(f"EdgeTTS failed: {e}")
            raise RuntimeError(f"EdgeTTS synthesis failed: {e}")
