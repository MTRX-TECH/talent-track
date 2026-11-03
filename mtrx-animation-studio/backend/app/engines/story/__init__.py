"""
MTRX Animation Studio - Story Engine Factory
"""

from app.config import settings
from app.engines.story.base import BaseStoryAdapter
from app.engines.story.local import LocalStoryAdapter
from app.engines.story.gemini import GeminiStoryAdapter


def get_story_adapter() -> BaseStoryAdapter:
    """Returns configured story adapter (Gemini Flash with fallback, or Local fallback)."""
    if settings.GEMINI_API_KEY:
        return GeminiStoryAdapter(api_key=settings.GEMINI_API_KEY, model_name=settings.GEMINI_MODEL_STORY)
    return LocalStoryAdapter()
