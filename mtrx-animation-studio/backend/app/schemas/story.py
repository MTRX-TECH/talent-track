"""
MTRX Animation Studio - Story & Bible Pydantic Schemas
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date

class StoryBibleBase(BaseModel):
    world_rules: str
    forbidden_tropes: Optional[str] = None
    visual_style_guide: str

class StoryBibleCreate(StoryBibleBase):
    pass

class StoryBibleResponse(StoryBibleBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    story_id: str
    version: int
    is_locked: bool
    locked_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

class StoryBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: str = Field(..., max_length=1000)
    genre: str = Field(..., max_length=50)
    visual_style: str = Field(..., max_length=50)
    primary_language: str = Field("ta", max_length=5)
    target_episodes: int = 7
    weekly_batch_id: Optional[str] = None

class StoryCreate(StoryBase):
    bible: Optional[StoryBibleCreate] = None

class StoryResponse(StoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    bibles: List[StoryBibleResponse] = []

class WeeklyBatchCreate(BaseModel):
    batch_number: int
    week_start_date: date

class WeeklyBatchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    batch_number: int
    week_start_date: date
    status: str
    created_at: datetime
    stories: List[StoryResponse] = []
