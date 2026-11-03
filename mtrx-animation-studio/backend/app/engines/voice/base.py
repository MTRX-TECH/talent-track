"""
MTRX Animation Studio - Base Voice Engine Adapter
Defines interface for voice synthesis, audio extraction, and metadata inspection.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseVoiceAdapter(ABC):
    """Abstract interface for all text-to-speech and audio adapters."""

    @abstractmethod
    def synthesize_narration(
        self,
        text: str,
        language: str,
        output_path: str,
        voice_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Synthesizes speech from text and saves to output_path.
        Returns dict with keys:
            - output_path (str)
            - duration_seconds (float)
            - sample_rate (int)
            - channels (int)
            - degraded (bool)
            - degraded_reason (Optional[str])
        """
        pass
