"""
MTRX Animation Studio - Jobs Router
Allows inspecting background jobs, their progress, and claiming status.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import json
import hashlib

from app.database import get_db
from app.models.job import Job
from app.schemas.job import JobCreate, JobResponse

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

@router.get("", response_model=List[JobResponse])
def list_jobs(status_filter: str = None, db: Session = Depends(get_db)):
    query = db.query(Job)
    if status_filter:
        query = query.filter(Job.status == status_filter)
    return query.order_by(Job.created_at.desc()).limit(100).all()

@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def enqueue_job(job_in: JobCreate, db: Session = Depends(get_db)):
    payload_str = json.dumps(job_in.payload, sort_keys=True)
    input_hash = hashlib.sha256(f"{job_in.job_type}:{job_in.entity_id}:{payload_str}".encode()).hexdigest()

    # Check for active duplicate job
    existing = db.query(Job).filter(
        Job.job_type == job_in.job_type,
        Job.entity_id == job_in.entity_id,
        Job.status.in_(["queued", "running"]),
        Job.input_hash == input_hash
    ).first()
    if existing:
        return existing

    job = Job(
        job_type=job_in.job_type,
        entity_type=job_in.entity_type,
        entity_id=job_in.entity_id,
        payload_json=payload_str,
        input_hash=input_hash,
        status="queued"
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
