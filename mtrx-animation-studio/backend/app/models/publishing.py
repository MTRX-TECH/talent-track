"""
MTRX Animation Studio - Publishing, Audit & Analytics Models
Enforces per-platform queue isolation, explicit metadata store, and audit logging.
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

class PublishMetadata(Base):
    """
    Dedicated store for platform-specific titles, descriptions, hashtags, captions, and privacy status.
    Keyed by (episode_variant_id, platform).
    """
    __tablename__ = "publish_metadata"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    episode_variant_id = Column(String(36), ForeignKey("episode_variants.id", ondelete="RESTRICT"), nullable=False)
    platform = Column(String(20), nullable=False)  # 'youtube', 'instagram', 'manual'
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    tags = Column(Text, nullable=True)             # Comma-separated tags
    caption = Column(Text, nullable=True)          # Instagram Reels caption
    privacy_status = Column(String(20), nullable=False, default="private")
    language = Column(String(5), nullable=False)   # 'ta' or 'en'
    scheduled_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("platform IN ('youtube', 'instagram', 'manual')", name="check_meta_platform"),
        CheckConstraint("privacy_status IN ('public', 'unlisted', 'private')", name="check_meta_privacy"),
        CheckConstraint("language IN ('ta', 'en')", name="check_meta_language"),
        UniqueConstraint("episode_variant_id", "platform", name="uq_variant_platform_meta"),
    )

    variant = relationship("EpisodeVariant", back_populates="publish_metadata")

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
    hold_reason = Column(String(500), nullable=True)
    contains_synthetic_media = Column(Boolean, nullable=False, default=True) # Mandatory AI disclosure
    made_for_kids = Column(Integer, nullable=False)                          # Explicit choice: 0 or 1, NO default!
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("platform IN ('youtube', 'instagram', 'manual')", name="check_pub_platform"),
        CheckConstraint("status IN ('queued', 'publishing', 'published', 'publish_failed', 'needs_manual', 'held')", name="check_pub_status"),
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
    Protected by SQLite BEFORE UPDATE and BEFORE DELETE triggers.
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
    Supports multi-account and per-language channel publishing (e.g., separate Tamil & English channels).
    """
    __tablename__ = "oauth_tokens"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    platform = Column(String(20), nullable=False)  # 'youtube' or 'instagram'
    account_name = Column(String(100), nullable=False, default="default")
    account_id = Column(String(100), nullable=False)
    access_token = Column(Text, nullable=False)       # Encrypted via machine-bound vault
    refresh_token = Column(Text, nullable=False)      # Encrypted via machine-bound vault
    token_expiry = Column(DateTime, nullable=False)
    token_type = Column(String(20), nullable=False, default="Bearer")
    scopes = Column(String(500), nullable=False)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("platform IN ('youtube', 'instagram')", name="check_token_platform"),
        UniqueConstraint("platform", "account_name", name="uq_platform_account"),
    )

class AnalyticsRecord(Base):
    """
    Genuine platform performance metrics.
    All numeric metrics are nullable and non-negative.
    Explicit source column separates API-fetched from manual/CSV entries.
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
    source = Column(String(20), nullable=False, default="manual_entry")  # 'api', 'manual_entry', 'csv_import'
    recorded_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("views IS NULL OR views >= 0", name="check_views_nonneg"),
        CheckConstraint("reach IS NULL OR reach >= 0", name="check_reach_nonneg"),
        CheckConstraint("likes IS NULL OR likes >= 0", name="check_likes_nonneg"),
        CheckConstraint("comments IS NULL OR comments >= 0", name="check_comments_nonneg"),
        CheckConstraint("shares IS NULL OR shares >= 0", name="check_shares_nonneg"),
        CheckConstraint("source IN ('api', 'manual_entry', 'csv_import')", name="check_analytics_source"),
        UniqueConstraint("publishing_job_id", "recorded_at", name="uq_analytics_job_time"),
    )

    publishing_job = relationship("PublishingQueue", back_populates="analytics_records")


class ChannelSnapshot(Base):
    """
    Channel-level audience and subscriber/follower growth tracking over time.
    """
    __tablename__ = "channel_snapshots"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    platform = Column(String(20), nullable=False)  # 'youtube', 'instagram'
    account_name = Column(String(100), nullable=False, default="default")
    subscribers_or_followers = Column(Integer, nullable=False)
    total_lifetime_views = Column(Integer, nullable=True)
    total_lifetime_posts = Column(Integer, nullable=True)
    source = Column(String(20), nullable=False, default="manual_entry")  # 'api', 'manual_entry', 'csv_import'
    recorded_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("platform IN ('youtube', 'instagram')", name="check_channel_platform"),
        CheckConstraint("subscribers_or_followers >= 0", name="check_subs_nonneg"),
        CheckConstraint("source IN ('api', 'manual_entry', 'csv_import')", name="check_snapshot_source"),
        UniqueConstraint("platform", "account_name", "recorded_at", name="uq_channel_snapshot_time"),
    )
