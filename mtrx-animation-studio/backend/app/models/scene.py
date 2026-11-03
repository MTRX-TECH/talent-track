"""
MTRX Animation Studio - Scene & Compositing Layer Models
Enforces complete database-level story isolation chain across stories, episodes, scenes, and characters.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, ForeignKey,
    ForeignKeyConstraint, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base

def gen_uuid() -> str:
    return str(uuid.uuid4())

class Scene(Base):
    __tablename__ = "scenes"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    story_id = Column(String(36), nullable=False)
    episode_id = Column(String(36), nullable=False)
    scene_number = Column(Integer, nullable=False)
    narration_text_en = Column(String(1000), nullable=True)
    narration_text_ta = Column(String(1000), nullable=True)
    background_prompt = Column(String(1000), nullable=False)
    background_image_path = Column(String(500), nullable=True)
    camera_motion = Column(String(30), nullable=False, default="zoom_in")
    duration_seconds = Column(Float, nullable=False, default=6.0)
    degraded = Column(Boolean, nullable=False, default=False)
    degraded_reason = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("camera_motion IN ('zoom_in', 'zoom_out', 'pan_left', 'pan_right', 'static')", name="check_scene_camera"),
        UniqueConstraint("episode_id", "scene_number", name="uq_ep_scene_num"),
        UniqueConstraint("story_id", "id", name="uq_scenes_story_id"),
        ForeignKeyConstraint(
            ["story_id", "episode_id"],
            ["episodes.story_id", "episodes.id"],
            name="fk_scene_episode_story",
            ondelete="RESTRICT"
        ),
    )

    episode = relationship("Episode", back_populates="scenes")
    character_layers = relationship("SceneCharacterLayer", back_populates="scene", cascade="all, delete-orphan")

class SceneCharacterLayer(Base):
    """
    Compositing instructions: Character expression cutout placement onto background plate.
    Database-level isolation:
      1. Scene belongs to same story_id.
      2. Character belongs to same story_id.
      3. Expression exists in character_expressions(character_id, expression_name).
    """
    __tablename__ = "scene_character_layers"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    story_id = Column(String(36), nullable=False)
    scene_id = Column(String(36), nullable=False)
    character_id = Column(String(36), nullable=False)
    expression_name = Column(String(30), nullable=False)
    position_x = Column(Integer, nullable=False, default=540)
    position_y = Column(Integer, nullable=False, default=1200)
    scale = Column(Float, nullable=False, default=1.0)
    z_index = Column(Integer, nullable=False, default=1)

    __table_args__ = (
        ForeignKeyConstraint(
            ["story_id", "scene_id"],
            ["scenes.story_id", "scenes.id"],
            name="fk_layer_scene_story",
            ondelete="RESTRICT"
        ),
        ForeignKeyConstraint(
            ["story_id", "character_id"],
            ["characters.story_id", "characters.id"],
            name="fk_layer_character_story",
            ondelete="RESTRICT"
        ),
        ForeignKeyConstraint(
            ["character_id", "expression_name"],
            ["character_expressions.character_id", "character_expressions.expression_name"],
            name="fk_layer_char_expression_exists",
            ondelete="RESTRICT"
        ),
    )

    scene = relationship("Scene", back_populates="character_layers")
