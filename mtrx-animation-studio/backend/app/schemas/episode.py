"""
MTRX Animation Studio - Episode, Variant & Plot Thread Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class EpisodeVariantResponse(BaseModel):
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

    class Config:
        from_attributes = True

class EpisodeBase(BaseModel):
    story_id: str
    episode_number: int
    title: str = Field(..., max_length=200)
    summary: str = Field(..., max_length=1000)
    is_finale: bool = False

class EpisodeCreate(EpisodeBase):
    pass

class EpisodeResponse(EpisodeBase):
    id: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    variants: List[EpisodeVariantResponse] = []

    class Config:
        from_attributes = True

class PlotThreadBase(BaseModel):
    story_id: str
    title: str
    description: str
    opened_in_episode_id: str

class PlotThreadCreate(PlotThreadBase):
    pass

class PlotThreadResponse(PlotThreadBase):
    id: str
    resolved_in_episode_id: Optional[str] = None
    status: str
    created_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True
