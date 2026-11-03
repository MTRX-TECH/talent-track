"""
MTRX Animation Studio - Weekly Batches Router
Manages 3-story weekly production batches (21 episodes).
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.story import WeeklyBatch
from app.schemas.story import WeeklyBatchCreate, WeeklyBatchResponse

router = APIRouter(prefix="/api/batches", tags=["Weekly Batches"])

@router.get("", response_model=List[WeeklyBatchResponse])
def list_batches(db: Session = Depends(get_db)):
    return db.query(WeeklyBatch).order_by(WeeklyBatch.batch_number.desc()).all()

@router.post("", response_model=WeeklyBatchResponse, status_code=status.HTTP_201_CREATED)
def create_batch(batch_in: WeeklyBatchCreate, db: Session = Depends(get_db)):
    existing = db.query(WeeklyBatch).filter(WeeklyBatch.batch_number == batch_in.batch_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Batch number already exists")

    batch = WeeklyBatch(
        batch_number=batch_in.batch_number,
        week_start_date=batch_in.week_start_date,
        status="planned"
    )
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return batch
