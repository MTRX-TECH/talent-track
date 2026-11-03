"""
MTRX Animation Studio - Image Engine Factory
"""

from app.config import settings
from app.engines.image.base import BaseImageAdapter
from app.engines.image.local import LocalMockImageAdapter
from app.engines.image.pollinations import PollinationsImageAdapter


def get_image_adapter() -> BaseImageAdapter:
    """Returns configured image adapter."""
    if settings.DEFAULT_IMAGE_PROVIDER == "pollinations":
        return PollinationsImageAdapter(
            api_key=settings.POLLINATIONS_API_KEY,
            rate_limit_seconds=settings.POLLINATIONS_RATE_LIMIT_SECONDS,
        )
    return LocalMockImageAdapter()
