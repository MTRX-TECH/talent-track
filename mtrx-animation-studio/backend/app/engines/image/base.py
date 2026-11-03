"""
MTRX Animation Studio - Base Image Engine Adapter
Defines interface for scene background generation and prompt execution.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseImageAdapter(ABC):
    """Abstract interface for image generation adapters."""

    @abstractmethod
    def generate_scene_background(
        self,
        prompt: str,
        output_path: str,
        width: int = 1080,
        height: int = 1920,
    ) -> Dict[str, Any]:
        """
        Generates or fetches an image plate matching the prompt.
        Saves output to output_path.
        Returns dict with keys:
            - output_path (str)
            - width (int)
            - height (int)
            - degraded (bool)
            - degraded_reason (Optional[str])
        """
        pass
