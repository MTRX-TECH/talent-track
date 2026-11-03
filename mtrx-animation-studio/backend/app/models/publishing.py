"""
MTRX Animation Studio - Publishing, Audit & Analytics Models
Enforces per-platform queue isolation, explicit COPPA made_for_kids choices, and audit logs.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base

def gen_uuid() -> str:
    return str(uuid.uuid4())

class PublishingQueue(Base):
    """
    Publishing Queue: Owns distribution status from 'queued' onward.
    """
    __tablename__ = "publishing_queue"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    episode_variant_id = Column(String(36), ForeignKey("episode_variants.id", ondelete="RESTRICT"), nullable=False)
    video_render_id = Column(String(36), ForeignKey("video_renders.id", ondelete="RESTRICT"), nullable=False)
    platform = Column(String(20), nullable=False)  # 'youtube', 'instagram', 'manual'
    status = Column(String(20), nullable=False, default="queued")
    scheduled_for = Column(DateTime, nullable=True)
    published_at = Column(DateTime, nullable=True)
    external_id = Column(String(100), nullable=True)        # YouTube Video ID or Instagram Media ID
    permalink = Column(String(500), nullable=True)
    remote_container_id = Column(String(100), nullable=True) # Resumable upload session / container ID
    attempts = Column(Integer, nullable=False, default=0)
    error_log = Column(Text, nullable=True)
    contains_synthetic_media = Column(Boolean, nullable=False, default=True) # Mandatory AI disclosure
    made_for_kids = Column(Integer, nullable=False)                          # Explicit choice: 0 or 1, NO default!
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("platform IN ('youtube', 'instagram', 'manual')", name="check_pub_platform"),
        CheckConstraint("status IN ('queued', 'publishing', 'published', 'publish_failed', 'needs_manual')", name="check_pub_status"),
        CheckConstraint("made_for_kids IN (0, 1)", name="check_made_for_kids_explicit"),
        UniqueConstraint("video_render_id", "platform", name="uq_render_platform"),
    )

    variant = relationship("EpisodeVariant", back_populates="publishing_jobs")
    video_render = relationship("VideoRender", back_populates="publishing_jobs")
    audit_logs = relationship("PublishAuditLog", back_populates="publishing_job")
    analytics_records = relationship("AnalyticsRecord", back_populates="publishing_job")

class PublishAuditLog(Base):
    """
    Append-only compliance audit trail for every distribution and scheduling event.
    """
    __tablename__ = "publish_audit_log"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    publishing_job_id = Column(String(36), ForeignKey("publishing_queue.id", ondelete="RESTRICT"), nullable=False)
    episode_variant_id = Column(String(36), nullable=False)
    platform = Column(String(20), nullable=False)
    action = Column(String(50), nullable=False)  # 'scheduled', 'approval_granted', 'upload_started', 'published', 'failed', 'manual_export'
    actor = Column(String(100), nullable=False, default="system")
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    details_json = Column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint("platform IN ('youtube', 'instagram', 'manual')", name="check_audit_platform"),
    )

    publishing_job = relationship("PublishingQueue", back_populates="audit_logs")

class OAuthToken(Base):
    """
    Encrypted Local Token Vault for third-party platforms.
    """
    __tablename__ = "oauth_tokens"

    platform = Column(String(20), primary_key=True)  # 'youtube' or 'instagram'
    account_id = Column(String(100), nullable=False)
    access_token = Column(Text, nullable=False)       # Encrypted via machine-bound vault
    refresh_token = Column(Text, nullable=False)      # Encrypted via machine-bound vault
    token_expiry = Column(DateTime, nullable=False)
    token_type = Column(String(20), nullable=False, default="Bearer")
    scopes = Column(String(500), nullable=False)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("platform IN ('youtube', 'instagram')", name="check_token_platform"),
    )

class AnalyticsRecord(Base):
    """
    Genuine platform performance metrics.
    All numeric metrics are nullable (NULL means unavailable/not reported, never fake 0).
    """
    __tablename__ = "analytics_records"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    publishing_job_id = Column(String(36), ForeignKey("publishing_queue.id", ondelete="RESTRICT"), nullable=False)
    platform = Column(String(20), nullable=False)
    external_id = Column(String(100), nullable=False)
    views = Column(Integer, nullable=True)
    reach = Column(Integer, nullable=True)
    likes = Column(Integer, nullable=True)
    comments = Column(Integer, nullable=True)
    shares = Column(Integer, nullable=True)
    avg_watch_time = Column(Float, nullable=True)
    retention_rate = Column(Float, nullable=True)
    recorded_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    publishing_job = relationship("PublishingQueue", back_populates="analytics_records")
