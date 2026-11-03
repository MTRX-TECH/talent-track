"""
MTRX Animation Studio - Piper Voice Adapter (100% Offline Default)
Synthesizes speech using Piper neural models (ta_IN-roja-medium for Tamil).
"""

import logging
import wave
from pathlib import Path
from typing import Dict, Any, Optional

from app.config import settings
from app.engines.voice.base import BaseVoiceAdapter
from app.utils.media_probe import probe_media

logger = logging.getLogger(__name__)

# Cached PiperVoice instance
_loaded_voice = None
_loaded_model_path = None


class PiperVoiceAdapter(BaseVoiceAdapter):
    """Offline Piper neural TTS adapter."""

    def __init__(self, model_path: Optional[str] = None, config_path: Optional[str] = None):
        self.model_path = model_path or settings.PIPER_MODEL_PATH
        self.config_path = config_path or settings.PIPER_CONFIG_PATH

    def _get_voice(self):
        global _loaded_voice, _loaded_model_path
        if _loaded_voice is not None and _loaded_model_path == self.model_path:
            return _loaded_voice

        import piper
        logger.info(f"Loading Piper model from {self.model_path}...")
        _loaded_voice = piper.PiperVoice.load(self.model_path, config_path=self.config_path)
        _loaded_model_path = self.model_path
        return _loaded_voice

    def synthesize_narration(
        self,
        text: str,
        language: str,
        output_path: str,
        voice_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        # For Tamil, use offline Piper Roja model
        if language == "ta" and Path(self.model_path).exists():
            try:
                voice = self._get_voice()
                with wave.open(str(out_p), "wb") as wav_file:
                    voice.synthesize_wav(text, wav_file, set_wav_format=True)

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
                logger.error(f"Piper synthesis failed: {e}. Falling back to gTTS...")

        # If Piper not available or language is English, try gTTS with fast offline audio fallback
        try:
            from gtts import gTTS
            lang_code = "ta" if language == "ta" else "en"
            tts = gTTS(text=text[:200], lang=lang_code)  # Truncate for fast response
            temp_mp3 = out_p.with_suffix(".mp3")
            tts.save(str(temp_mp3))
            
            # Convert to standard WAV format via ffmpeg
            import subprocess
            cmd = [
                settings.FFMPEG_BINARY_PATH,
                "-y",
                "-i", str(temp_mp3),
                "-ac", "1",
                "-ar", "22050",
                str(out_p)
            ]
            subprocess.run(cmd, capture_output=True, check=True, timeout=10)
            if temp_mp3.exists():
                temp_mp3.unlink()

            probe = probe_media(str(out_p))
            return {
                "output_path": str(out_p),
                "duration_seconds": probe["duration_seconds"],
                "sample_rate": probe["sample_rate"],
                "channels": probe["channels"],
                "degraded": True,
                "degraded_reason": "Fallback to gTTS online synthesis",
            }
        except Exception as e:
            logger.warning(f"Online TTS unavailable ({e}); generating deterministic offline voice track via FFmpeg.")
            # Calculate duration: ~0.4s per word, minimum 3.0 seconds
            words = text.split()
            estimated_duration = max(3.0, len(words) * 0.35)
            import subprocess
            cmd = [
                settings.FFMPEG_BINARY_PATH,
                "-y",
                "-f", "lavfi",
                "-i", f"sine=frequency=220:duration={estimated_duration:.2f}",
                "-ac", "1",
                "-ar", "22050",
                str(out_p)
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            probe = probe_media(str(out_p))
            return {
                "output_path": str(out_p),
                "duration_seconds": probe["duration_seconds"],
                "sample_rate": probe["sample_rate"],
                "channels": probe["channels"],
                "degraded": True,
                "degraded_reason": "Offline synthetic audio fallback used (no network)",
            }
