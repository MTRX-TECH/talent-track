"""
MTRX Animation Studio - Gemini Story Engine Adapter
Uses Google Gemini Flash (configurable model in .env e.g. gemini-2.0-flash / gemini-2.5-flash / gemini-3.x-flash)
with JSON structured generation and automatic graceful fallback to LocalStoryAdapter.
"""

import hashlib
import json
import logging
import time
from typing import Dict, Any, List, Optional
import httpx

from app.config import settings
from app.engines.story.base import BaseStoryAdapter
from app.engines.story.local import LocalStoryAdapter

logger = logging.getLogger(__name__)


class GeminiStoryAdapter(BaseStoryAdapter):
    """Gemini Flash adapter with structured JSON outputs and offline fallback."""

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model_name = model_name or settings.GEMINI_MODEL_STORY
        self.fallback_adapter = LocalStoryAdapter()
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent"

    def _call_gemini_json(self, prompt: str, system_instruction: str) -> Optional[Dict[str, Any]]:
        """Invokes Gemini with JSON output formatting."""
        if not self.api_key:
            logger.info("GEMINI_API_KEY not configured. Using LocalStoryAdapter fallback.")
            return None

        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "system_instruction": {
                "parts": [{"text": system_instruction}]
            },
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": 0.7,
                "maxOutputTokens": 8192,
            }
        }

        try:
            start_time = time.time()
            response = httpx.post(
                f"{self.base_url}?key={self.api_key}",
                headers=headers,
                json=payload,
                timeout=60.0,
            )
            elapsed = time.time() - start_time

            if response.status_code == 200:
                data = response.json()
                text_content = data["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(text_content)
                logger.info(f"Gemini API returned valid structured JSON in {elapsed:.2f}s")
                return parsed
            else:
                logger.warning(
                    f"Gemini API returned HTTP {response.status_code}: {response.text}. Falling back to local."
                )
                return None
        except Exception as e:
            logger.error(f"Error calling Gemini API: {e}. Falling back to local adapter.")
            return None

    def generate_story_bible(
        self,
        story_title: str,
        story_concept: str,
        genre: str,
        visual_style: str,
        target_audience: str = "general",
    ) -> Dict[str, Any]:
        prompt = (
            f"Generate a detailed Story Bible for an animated series titled '{story_title}'.\n"
            f"Concept: {story_concept}\n"
            f"Genre: {genre}\n"
            f"Visual Style: {visual_style}\n"
            f"Target Audience: {target_audience}\n"
            "Return JSON matching this schema:\n"
            "{\n"
            '  "world_rules": "string with core physical and magical/technological rules",\n'
            '  "forbidden_tropes": "string listing clichés and forbidden narrative elements",\n'
            '  "visual_style_guide": "string describing visual framing, palette, character design constraints",\n'
            '  "character_archetypes": [{"role": "protagonist", "expression_range": ["neutral", "happy", "determined"]}]\n'
            "}"
        )
        sys_prompt = "You are an expert anime director and showrunner creating high-retention episodic animated series."

        result = self._call_gemini_json(prompt, sys_prompt)
        if result and "world_rules" in result:
            result["degraded"] = False
            result["degraded_reason"] = None
            return result

        fallback = self.fallback_adapter.generate_story_bible(
            story_title, story_concept, genre, visual_style, target_audience
        )
        fallback["degraded"] = True
        fallback["degraded_reason"] = (
            "Gemini API unconfigured or unreachable. Generated via LocalStoryAdapter fallback."
        )
        return fallback

    def generate_episode_arc(
        self,
        story_id: str,
        story_title: str,
        story_description: str,
        genre: str,
        bible: Dict[str, Any],
        characters: List[Dict[str, Any]],
        num_episodes: int = 7,
    ) -> List[Dict[str, Any]]:
        char_list_str = ", ".join([f"{c.get('name', 'Hero')} ({c.get('role', 'protagonist')})" for c in characters])
        prompt = (
            f"Generate a 7-episode narrative arc for the animated series '{story_title}'.\n"
            f"Description: {story_description}\n"
            f"Genre: {genre}\n"
            f"Characters: {char_list_str}\n"
            f"World Rules: {bible.get('world_rules', '')}\n\n"
            "CRITICAL REQUIREMENT: Exactly 7 interconnected episodes. Episode 1 must establish the premise. "
            "Episodes 2-6 must end on hooks/cliffhangers. Episode 7 MUST provide a definitive climax, resolution, "
            "and close ALL open plot threads.\n"
            "Return JSON as an array of 7 objects with keys:\n"
            "[\n"
            "  {\n"
            '    "episode_number": 1,\n'
            '    "title": "string",\n'
            '    "synopsis": "string",\n'
            '    "premise": "string",\n'
            '    "conflict": "string",\n'
            '    "climax": "string",\n'
            '    "resolution_or_cliffhanger": "string",\n'
            '    "plot_threads_opened": ["string"],\n'
            '    "plot_threads_resolved": ["string"]\n'
            "  }\n"
            "]"
        )
        sys_prompt = "You are a master episodic animator and narrative engineer. Return strict JSON only."

        result = self._call_gemini_json(prompt, sys_prompt)
        if result and isinstance(result, list) and len(result) >= num_episodes:
            return result[:num_episodes]

        return self.fallback_adapter.generate_episode_arc(
            story_id, story_title, story_description, genre, bible, characters, num_episodes
        )

    def generate_episode_scenes(
        self,
        story_id: str,
        episode_id: str,
        episode_number: int,
        episode_title: str,
        synopsis: str,
        characters: List[Dict[str, Any]],
        visual_style: str,
        target_duration_seconds: int = 120,
    ) -> List[Dict[str, Any]]:
        char_info = json.dumps([{"id": c.get("id"), "name": c.get("name")} for c in characters])
        prompt = (
            f"Generate 10 to 14 cinematic scenes for Episode {episode_number}: '{episode_title}'.\n"
            f"Synopsis: {synopsis}\n"
            f"Characters available: {char_info}\n"
            f"Visual Style: {visual_style}\n"
            f"Target total duration: {target_duration_seconds} seconds (sum of duration_seconds must equal ~{target_duration_seconds}s).\n"
            "Requirements for each scene:\n"
            "1. narration_text_en: engaging English narration / voiceover.\n"
            "2. narration_text_ta: authentic, natural colloquial Tamil narration matching the exact scene.\n"
            "3. background_prompt: visual prompt for image generation in 9:16 vertical anime style.\n"
            "4. camera_motion: one of ['zoom_in', 'zoom_out', 'pan_left', 'pan_right', 'static'].\n"
            "5. duration_seconds: float between 6.0 and 12.0.\n"
            "6. character_layers: list of objects {character_id, expression_name, position_x, position_y, scale, z_index}.\n"
            "7. canon_state_changes: list of strings (state updates for continuity ledger).\n"
            "Return JSON as an array of scene objects."
        )
        sys_prompt = "You are a bilingual animation director fluent in both Tamil and English. Output valid JSON only."

        result = self._call_gemini_json(prompt, sys_prompt)
        if result and isinstance(result, list) and len(result) >= 5:
            for s in result:
                s["degraded"] = False
                s["degraded_reason"] = None
            return result

        return self.fallback_adapter.generate_episode_scenes(
            story_id, episode_id, episode_number, episode_title, synopsis, characters, visual_style, target_duration_seconds
        )
