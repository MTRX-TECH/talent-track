"""
MTRX Animation Studio - Job Pydantic Schemas
"""

from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class JobCreate(BaseModel):
    job_type: str
    entity_type: str
    entity_id: str
    payload: dict = {}

class JobResponse(BaseModel):
    id: str
    job_type: str
    entity_type: str
    entity_id: str
    status: str
    stage: str
    attempt_count: int
    progress_pct: int
    error_message: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
