"""
MTRX Animation Studio - Episode, Variant, Scene & Review Schemas
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


class CharacterLayerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    story_id: str
    scene_id: str
    character_id: str
    expression_name: str
    position_x: int
    position_y: int
    scale: float
    z_index: int


class SceneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    story_id: str
    episode_id: str
    scene_number: int
    narration_text_en: Optional[str] = None
    narration_text_ta: Optional[str] = None
    background_prompt: str
    background_image_path: Optional[str] = None
    camera_motion: str
    duration_seconds: float
    degraded: bool
    degraded_reason: Optional[str] = None
    created_at: datetime
    character_layers: List[CharacterLayerResponse] = []


class SceneImageReplaceRequest(BaseModel):
    image_path: Optional[str] = None
    new_prompt: Optional[str] = None


class ReviewCreate(BaseModel):
    stage: str = Field(..., description="tamil_review, script_review, english_review, or render_review")
    reviewer: str = Field(..., max_length=100)
    decision: str = Field(..., description="approved, rejected, or changes_requested")
    notes: Optional[str] = None
    degraded_override: bool = Field(False, description="Explicit human override when approving a degraded variant")
    override_reason: Optional[str] = Field(None, max_length=500, description="Reason for overriding degraded status")


class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    episode_variant_id: str
    stage: str
    reviewer: str
    decision: str
    notes: Optional[str] = None
    script_hash: Optional[str] = None
    degraded_override: bool = False
    override_reason: Optional[str] = None
    created_at: datetime


class EpisodeVariantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    episode_id: str
    language: str
    status: str
    degraded: bool
    degraded_reason: Optional[str] = None
    script_text: Optional[str] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    approval_render_hash: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class VideoRenderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    episode_variant_id: str
    file_path: str
    asset_hash: str
    duration_seconds: float
    file_size_bytes: int
    width: int
    height: int
    fps: int
    video_codec: str
    audio_codec: str
    is_validated: bool
    rendered_at: datetime


class EpisodeBase(BaseModel):
    story_id: str
    episode_number: int
    title: str = Field(..., max_length=200)
    summary: Optional[str] = Field(None, max_length=1000)
    synopsis: Optional[str] = Field(None, max_length=1000)
    premise: Optional[str] = None
    conflict: Optional[str] = None
    climax: Optional[str] = None
    resolution: Optional[str] = None
    is_finale: bool = False


class EpisodeCreate(EpisodeBase):
    pass


class EpisodeResponse(EpisodeBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    variants: List[EpisodeVariantResponse] = []


class PlotThreadBase(BaseModel):
    story_id: str
    title: str
    description: str
    opened_in_episode_id: str


class PlotThreadCreate(PlotThreadBase):
    pass


class PlotThreadResponse(PlotThreadBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    resolved_in_episode_id: Optional[str] = None
    status: str
    created_at: datetime
    resolved_at: Optional[datetime] = None
