"""
MTRX Animation Studio - Voice Engine Factory
"""

from app.config import settings
from app.engines.voice.base import BaseVoiceAdapter
from app.engines.voice.piper import PiperVoiceAdapter
from app.engines.voice.edge import EdgeTTSAdapter
from app.engines.voice.imported import ImportedAudioAdapter


def get_voice_adapter(provider: str = None) -> BaseVoiceAdapter:
    """Returns configured voice adapter."""
    chosen = provider or settings.DEFAULT_VOICE_PROVIDER
    if chosen == "edge-tts":
        return EdgeTTSAdapter()
    elif chosen == "imported":
        return ImportedAudioAdapter()
    return PiperVoiceAdapter()
