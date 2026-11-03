"""
MTRX Animation Studio - Pollinations AI Image Adapter
Fetches 1080x1920 vertical background plates with rate-limiting queue and offline fallback.
"""

import logging
import threading
import time
import urllib.parse
from pathlib import Path
from typing import Dict, Any, Optional
import httpx
from PIL import Image

from app.config import settings
from app.engines.image.base import BaseImageAdapter
from app.engines.image.local import LocalMockImageAdapter

logger = logging.getLogger(__name__)

# Global rate limiter lock and timestamp to enforce spacing across threads
_rate_limit_lock = threading.Lock()
_last_request_time = 0.0


class PollinationsImageAdapter(BaseImageAdapter):
    """Adapter for Pollinations.ai with token-bucket spacing and graceful offline fallback."""

    def __init__(self, api_key: Optional[str] = None, rate_limit_seconds: Optional[int] = None):
        self.api_key = api_key or settings.POLLINATIONS_API_KEY
        self.rate_limit_seconds = (
            rate_limit_seconds if rate_limit_seconds is not None else settings.POLLINATIONS_RATE_LIMIT_SECONDS
        )
        self.fallback_adapter = LocalMockImageAdapter()

    def _wait_for_rate_limit(self):
        """Enforces rate limit spacing between external image requests."""
        global _last_request_time
        with _rate_limit_lock:
            now = time.time()
            elapsed = now - _last_request_time
            if elapsed < self.rate_limit_seconds:
                sleep_duration = self.rate_limit_seconds - elapsed
                logger.info(f"Pollinations rate limit throttle: sleeping {sleep_duration:.2f}s")
                time.sleep(sleep_duration)
            _last_request_time = time.time()

    def generate_scene_background(
        self,
        prompt: str,
        output_path: str,
        width: int = 1080,
        height: int = 1920,
    ) -> Dict[str, Any]:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        # Sanitize prompt and encode for URL
        clean_prompt = prompt.strip().replace("\n", " ")
        encoded_prompt = urllib.parse.quote(clean_prompt)
        
        # Pollinations vertical 9:16 URL
        # For free tier, 720x1280 or 1080x1920
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"

        headers = {
            "User-Agent": "MTRXAnimationStudio/1.0 (Windows 11; AI Studio)",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        max_retries = 3
        backoff = 3.0

        for attempt in range(max_retries):
            try:
                self._wait_for_rate_limit()
                logger.info(f"Requesting Pollinations image (attempt {attempt + 1}/{max_retries})...")
                
                with httpx.Client(timeout=45.0) as client:
                    response = client.get(url, headers=headers)

                if response.status_code == 200 and len(response.content) > 1000:
                    with open(out_p, "wb") as f:
                        f.write(response.content)
                    
                    # Verify image validity
                    with Image.open(out_p) as img:
                        img.verify()

                    logger.info(f"Successfully generated Pollinations background at {out_p}")
                    return {
                        "output_path": str(out_p),
                        "width": width,
                        "height": height,
                        "degraded": False,
                        "degraded_reason": None,
                    }
                elif response.status_code == 429:
                    logger.warning(f"Pollinations HTTP 429 Too Many Requests. Backoff {backoff}s...")
                    time.sleep(backoff)
                    backoff *= 2.0
                else:
                    logger.warning(f"Pollinations returned HTTP {response.status_code}. Retrying...")
                    time.sleep(backoff)
            except Exception as e:
                logger.warning(f"Error fetching Pollinations image (attempt {attempt + 1}): {e}")
                time.sleep(backoff)
                backoff *= 2.0

        logger.info("Pollinations failed or offline; activating LocalMockImageAdapter fallback.")
        fallback_res = self.fallback_adapter.generate_scene_background(prompt, output_path, width, height)
        fallback_res["degraded"] = True
        fallback_res["degraded_reason"] = "Pollinations API unavailable; rendered with Local Mock Canvas."
        return fallback_res
