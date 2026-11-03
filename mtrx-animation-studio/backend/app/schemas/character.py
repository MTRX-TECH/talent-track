"""
MTRX Animation Studio - Character & Expression Schemas
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime

class CharacterExpressionBase(BaseModel):
    expression_name: str
    png_file_path: str
    asset_hash: str

class CharacterExpressionResponse(CharacterExpressionBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    character_id: str
    created_at: datetime

class CharacterBase(BaseModel):
    story_id: str
    name: str = Field(..., max_length=100)
    role: str = Field(..., max_length=50)
    personality: str = Field(..., max_length=500)
    appearance_dna: str = Field(..., max_length=1000)
    clothing_dna: str = Field(..., max_length=1000)
    voice_profile: str = Field(..., max_length=100)

class CharacterCreate(CharacterBase):
    pass

class CharacterResponse(CharacterBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    is_archived: bool
    created_at: datetime
    expressions: List[CharacterExpressionResponse] = []
