"""
MTRX Animation Studio - Base Story Engine Adapter
Defines interface for AI-driven story generation, episode planning, and scene breakdown.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class BaseStoryAdapter(ABC):
    """Abstract interface for all story generation adapters."""

    @abstractmethod
    def generate_story_bible(
        self,
        story_title: str,
        story_concept: str,
        genre: str,
        visual_style: str,
        target_audience: str = "general",
    ) -> Dict[str, Any]:
        """
        Generates world rules, visual style guide, and forbidden tropes.
        Returns dict with keys:
            - world_rules (str)
            - forbidden_tropes (str)
            - visual_style_guide (str)
            - character_archetypes (list[dict])
            - degraded (bool)
            - degraded_reason (Optional[str])
        """
        pass

    @abstractmethod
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
        """
        Generates 7 interconnected episodes ensuring:
        - Episode 1 is introduction & inciting incident
        - Episodes 2-6 build rising action, complications, and cliffhangers
        - Episode 7 is a definitive climax and story finale
        Returns list of episode dicts.
        """
        pass

    @abstractmethod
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
        """
        Generates 10-18 scenes for a 2-3 minute episode with:
        - narration_text_en
        - narration_text_ta
        - background_prompt
        - camera_motion ('zoom_in', 'zoom_out', 'pan_left', 'pan_right', 'static')
        - duration_seconds (6.0 - 12.0s)
        - character_layers: list of {character_id, expression_name, position_x, position_y, scale, z_index}
        - canon_state_changes: list of strings
        """
        pass
