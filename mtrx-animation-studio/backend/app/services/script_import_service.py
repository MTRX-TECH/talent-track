"""
MTRX Animation Studio - Script Import Service
Enables importing pre-written or externally-generated story scripts (ChatGPT, Claude, manual authoring)
into MTRX Studio with strict schema validation, character binding, and automated review-gate resetting.
"""

import hashlib
import json
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from app.models import (
    Story, Episode, EpisodeVariant, Scene, SceneCharacterLayer,
    Character, CharacterExpression
)
from app.services.pipeline_service import PipelineService

logger = logging.getLogger(__name__)

ALLOWED_CAMERA_MOTIONS = {"zoom_in", "zoom_out", "pan_left", "pan_right", "static"}
ALLOWED_EXPRESSIONS = {"neutral", "happy", "angry", "sad", "surprised", "talking"}


class CharacterLayerImport(BaseModel):
    character_name: str = Field(..., min_length=1, max_length=100)
    expression_name: str = Field("neutral", max_length=30)
    position_x: int = Field(540, ge=0, le=1080)
    position_y: int = Field(1400, ge=0, le=1920)
    scale: float = Field(1.0, gt=0.0, le=3.0)
    z_index: int = Field(1, ge=0, le=10)

    @field_validator("expression_name")
    @classmethod
    def validate_expression(cls, v: str) -> str:
        clean = v.strip().lower()
        if clean not in ALLOWED_EXPRESSIONS:
            raise ValueError(f"Invalid expression '{v}'. Must be one of {sorted(ALLOWED_EXPRESSIONS)}")
        return clean


class SceneImport(BaseModel):
    scene_number: int = Field(..., ge=1, le=100)
    narration_text_ta: Optional[str] = None
    narration_text_en: Optional[str] = None
    background_prompt: str = Field(..., min_length=3, max_length=500)
    camera_motion: str = Field("zoom_in", description="zoom_in, zoom_out, pan_left, pan_right, static")
    duration_seconds: float = Field(8.0, ge=2.0, le=60.0)
    character_layers: List[CharacterLayerImport] = []

    @field_validator("camera_motion")
    @classmethod
    def validate_motion(cls, v: str) -> str:
        if v not in ALLOWED_CAMERA_MOTIONS:
            raise ValueError(f"Invalid camera_motion '{v}'. Must be one of {sorted(ALLOWED_CAMERA_MOTIONS)}")
        return v

    @field_validator("background_prompt")
    @classmethod
    def validate_content(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("background_prompt cannot be blank")
        return v.strip()


class ScriptImportPayload(BaseModel):
    episode_title: Optional[str] = Field(None, max_length=200)
    episode_summary: Optional[str] = None
    scenes: List[SceneImport] = Field(..., min_length=1, description="List of scene objects")


class ScriptImportService:
    def __init__(self, db: Session):
        self.db = db

    def import_script(
        self,
        episode_id: str,
        payload: ScriptImportPayload,
        actor: str = "studio_director"
    ) -> Dict[str, Any]:
        """
        Imports structured script into an episode:
        1. Validates scene continuity and content.
        2. Resolves or binds characters to the story.
        3. Persists Scene and SceneCharacterLayer records.
        4. Calculates new script hash and resets Tamil Review Gate.
        5. Invalidates any existing render approvals and holds queued jobs.
        """
        episode = self.db.query(Episode).filter(Episode.id == episode_id).first()
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")

        story = self.db.query(Story).filter(Story.id == episode.story_id).first()

        # Update episode metadata if provided
        if payload.episode_title:
            episode.title = payload.episode_title.strip()
        if payload.episode_summary:
            episode.summary = payload.episode_summary.strip()

        # Ensure scene numbers are unique and sorted
        sorted_scenes = sorted(payload.scenes, key=lambda s: s.scene_number)
        seen_numbers = set()
        for sc in sorted_scenes:
            if sc.scene_number in seen_numbers:
                raise ValueError(f"Duplicate scene_number {sc.scene_number} in import payload")
            seen_numbers.add(sc.scene_number)
            if not sc.narration_text_ta and not sc.narration_text_en:
                raise ValueError(f"Scene {sc.scene_number} must have narration in Tamil, English, or both")

        # Resolve or create characters and expressions in story
        char_map = {}
        for sc in sorted_scenes:
            for lyr in sc.character_layers:
                c_name = lyr.character_name.strip()
                if c_name not in char_map:
                    # Look up character in this story
                    char = self.db.query(Character).filter(
                        Character.story_id == story.id,
                        Character.name.ilike(c_name)
                    ).first()

                    if not char:
                        char = Character(
                            story_id=story.id,
                            name=c_name,
                            role="supporting",
                            personality="Imported character",
                            appearance_dna=f"{c_name} in {story.visual_style} style",
                            clothing_dna="Traditional attire",
                            voice_profile="Natural Tamil/English voice"
                        )
                        self.db.add(char)
                        self.db.flush()
                    char_map[c_name] = char

                char = char_map[c_name]
                # Ensure expression exists
                expr = self.db.query(CharacterExpression).filter(
                    CharacterExpression.character_id == char.id,
                    CharacterExpression.expression_name == lyr.expression_name
                ).first()
                if not expr:
                    expr_hash = hashlib.sha256(f"{char.id}:{lyr.expression_name}".encode("utf-8")).hexdigest()
                    expr = CharacterExpression(
                        character_id=char.id,
                        expression_name=lyr.expression_name,
                        png_file_path=f"C:/mtrx-studio/storage/characters/{story.id}/{char.id}/{lyr.expression_name}.png",
                        asset_hash=expr_hash,
                    )
                    self.db.add(expr)
                    self.db.flush()

        # Delete old scene layers and scenes for this episode
        old_scenes = self.db.query(Scene).filter(Scene.episode_id == episode.id).all()
        for old_sc in old_scenes:
            self.db.query(SceneCharacterLayer).filter(SceneCharacterLayer.scene_id == old_sc.id).delete()
            self.db.delete(old_sc)
        self.db.flush()

        # Insert new scenes and character layers
        created_scenes = []
        for sc in sorted_scenes:
            new_sc = Scene(
                story_id=story.id,
                episode_id=episode.id,
                scene_number=sc.scene_number,
                narration_text_ta=sc.narration_text_ta.strip() if sc.narration_text_ta else None,
                narration_text_en=sc.narration_text_en.strip() if sc.narration_text_en else None,
                background_prompt=sc.background_prompt.strip(),
                camera_motion=sc.camera_motion,
                duration_seconds=sc.duration_seconds,
            )
            self.db.add(new_sc)
            self.db.flush()

            for lyr in sc.character_layers:
                c_obj = char_map[lyr.character_name.strip()]
                sc_layer = SceneCharacterLayer(
                    story_id=story.id,
                    scene_id=new_sc.id,
                    character_id=c_obj.id,
                    expression_name=lyr.expression_name,
                    position_x=lyr.position_x,
                    position_y=lyr.position_y,
                    scale=lyr.scale,
                    z_index=lyr.z_index,
                )
                self.db.add(sc_layer)

            created_scenes.append(new_sc)

        # Invalidate approvals and reset gates via PipelineService
        pipeline = PipelineService(self.db)
        pipeline.invalidate_episode_approvals(episode.id, reason="Script imported")

        # Explicitly set Tamil variant to 'tamil_review_pending'
        var_ta = self.db.query(EpisodeVariant).filter(
            EpisodeVariant.episode_id == episode.id,
            EpisodeVariant.language == "ta"
        ).first()
        if var_ta:
            var_ta.status = "tamil_review_pending"

        self.db.commit()

        # Compute new hashes
        ta_hash = pipeline.get_variant_script_hash(var_ta) if var_ta else None

        return {
            "status": "success",
            "episode_id": episode.id,
            "story_id": story.id,
            "scenes_imported": len(created_scenes),
            "tamil_script_hash": ta_hash,
            "tamil_status": var_ta.status if var_ta else None,
            "imported_by": actor,
        }
