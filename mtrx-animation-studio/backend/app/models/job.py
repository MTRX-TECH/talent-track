"""
MTRX Animation Studio - Persistent Jobs & Provider Telemetry Models
Supports crash recovery, worker leases, heartbeats, and idempotent task execution.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey, CheckConstraint, Index, text
)
from sqlalchemy.orm import relationship
from app.database import Base

def gen_uuid() -> str:
    return str(uuid.uuid4())

class Job(Base):
    """
    Persistent Job State Machine: Independent from HTTP threads.
    Supports atomic leases, worker heartbeats, and input-hash deduplication.
    """
    __tablename__ = "jobs"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    job_type = Column(String(50), nullable=False)    # 'script_gen', 'image_gen', 'audio_synth', 'render_video'
    entity_type = Column(String(50), nullable=False) # 'episode_variant', 'scene', 'render', 'publish'
    entity_id = Column(String(36), nullable=False)
    status = Column(String(20), nullable=False, default="queued")
    stage = Column(String(50), nullable=False, default="init")
    attempt_count = Column(Integer, nullable=False, default=0)
    max_retries = Column(Integer, nullable=False, default=3)
    payload_json = Column(Text, nullable=False)
    input_hash = Column(String(64), nullable=False)  # SHA256 of inputs for cache hit/resume
    progress_pct = Column(Integer, nullable=False, default=0)
    error_message = Column(Text, nullable=True)
    locked_by = Column(String(100), nullable=True)   # Worker lease ID
    locked_at = Column(DateTime, nullable=True)
    heartbeat_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint("status IN ('queued', 'running', 'completed', 'failed', 'retrying', 'cancelled')", name="check_job_status"),
        Index("idx_jobs_claim", "status", "job_type"),
        Index("idx_jobs_hash", "input_hash"),
        Index(
            "uq_jobs_active",
            "job_type", "entity_id", "input_hash",
            unique=True,
            sqlite_where=text("status IN ('queued', 'running', 'retrying')")
        ),
    )

    provider_runs = relationship("ProviderRun", back_populates="job")

class ProviderRun(Base):
    """
    Detailed audit log for every external or local AI model invocation.
    """
    __tablename__ = "provider_runs"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    job_id = Column(String(36), ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True)
    adapter_name = Column(String(50), nullable=False)
    model_name = Column(String(100), nullable=False)
    prompt_hash = Column(String(64), nullable=False)
    params_json = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=False)
    quota_cost = Column(Float, nullable=False, default=0.0)
    degraded = Column(Boolean, nullable=False, default=False)
    degraded_reason = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    job = relationship("Job", back_populates="provider_runs")
