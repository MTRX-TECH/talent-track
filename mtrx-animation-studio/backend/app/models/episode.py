"""
MTRX Animation Studio - Episode, Language Variant, Plot Thread & Review Models
Enforces composite story isolation on plot threads & continuity ledgers, and strict approval binding checks.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, Text, ForeignKey,
    ForeignKeyConstraint, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base

def gen_uuid() -> str:
    return str(uuid.uuid4())

class Episode(Base):
    __tablename__ = "episodes"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    story_id = Column(String(36), ForeignKey("stories.id", ondelete="RESTRICT"), nullable=False)
    episode_number = Column(Integer, nullable=False)  # 1 to 7
    title = Column(String(200), nullable=False)
    summary = Column(String(1000), nullable=False)
    is_finale = Column(Boolean, nullable=False, default=False)
    is_archived = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("episode_number >= 1 AND episode_number <= 7", name="check_ep_number"),
        UniqueConstraint("story_id", "episode_number", name="uq_story_episode"),
        UniqueConstraint("story_id", "id", name="uq_episodes_story_id"),
    )

    story = relationship("Story", back_populates="episodes")
    variants = relationship("EpisodeVariant", back_populates="episode", cascade="all, delete-orphan")
    scenes = relationship("Scene", back_populates="episode", cascade="all, delete-orphan")
    continuity_ledger = relationship("ContinuityLedger", back_populates="episode", uselist=False, cascade="all, delete-orphan")

class EpisodeVariant(Base):
    """
    Per-Language Variant: Represents an episode in a specific language (Tamil or English).
    Owns generation status, degraded flag, review notes, and exact render hash approval.
    """
    __tablename__ = "episode_variants"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    episode_id = Column(String(36), ForeignKey("episodes.id", ondelete="RESTRICT"), nullable=False)
    language = Column(String(5), nullable=False)  # 'ta' or 'en'
    status = Column(String(30), nullable=False, default="draft")
    degraded = Column(Boolean, nullable=False, default=False)
    degraded_reason = Column(String(500), nullable=True)
    script_text = Column(Text, nullable=True)
    approved_by = Column(String(100), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    approval_render_hash = Column(String(64), nullable=True)  # Bound to exact VideoRender asset_hash!
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("language IN ('ta', 'en')", name="check_variant_lang"),
        CheckConstraint(
            "status IN ('draft', 'scripting', 'script_needs_review', 'tamil_review_pending', "
            "'generating_assets', 'compositing', 'rendering', 'render_failed', 'needs_review', 'approved')",
            name="check_variant_status"
        ),
        CheckConstraint(
            "status <> 'approved' OR (approved_by IS NOT NULL AND approved_at IS NOT NULL AND approval_render_hash IS NOT NULL)",
            name="check_approval_binding"
        ),
        UniqueConstraint("episode_id", "language", name="uq_ep_variant_lang"),
    )

    episode = relationship("Episode", back_populates="variants")
    audio_tracks = relationship("AudioTrack", back_populates="variant")
    subtitles = relationship("Subtitle", back_populates="variant", uselist=False)
    video_renders = relationship("VideoRender", back_populates="variant")
    publishing_jobs = relationship("PublishingQueue", back_populates="variant")
    review_logs = relationship("ReviewLog", back_populates="variant")
    publish_metadata = relationship("PublishMetadata", back_populates="variant")

class PlotThread(Base):
    """
    Relational narrative thread tracking: Composite foreign key enforces that both opened_in
    and resolved_in episodes belong to the exact same story_id.
    """
    __tablename__ = "plot_threads"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    story_id = Column(String(36), ForeignKey("stories.id", ondelete="RESTRICT"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), nullable=False)
    opened_in_episode_id = Column(String(36), nullable=False)
    resolved_in_episode_id = Column(String(36), nullable=True)
    status = Column(String(20), nullable=False, default="open")  # 'open', 'resolved', 'cliffhanger'
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint("status IN ('open', 'resolved', 'cliffhanger')", name="check_thread_status"),
        ForeignKeyConstraint(
            ["story_id", "opened_in_episode_id"],
            ["episodes.story_id", "episodes.id"],
            name="fk_thread_opened_ep",
            ondelete="RESTRICT"
        ),
        ForeignKeyConstraint(
            ["story_id", "resolved_in_episode_id"],
            ["episodes.story_id", "episodes.id"],
            name="fk_thread_resolved_ep",
            ondelete="SET NULL"
        ),
    )

    story = relationship("Story", back_populates="plot_threads")

class ContinuityLedger(Base):
    """
    Per-Episode Canon State Audit: Composite foreign key ensures episode belongs to the story.
    """
    __tablename__ = "continuity_ledger"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    episode_id = Column(String(36), unique=True, nullable=False)
    story_id = Column(String(36), ForeignKey("stories.id", ondelete="RESTRICT"), nullable=False)
    canon_state_changes = Column(Text, nullable=False)  # JSON array of state facts
    signed_off_by = Column(String(100), nullable=True)
    signed_off_at = Column(DateTime, nullable=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ["story_id", "episode_id"],
            ["episodes.story_id", "episodes.id"],
            name="fk_ledger_episode_story",
            ondelete="RESTRICT"
        ),
    )

    episode = relationship("Episode", back_populates="continuity_ledger")

class ReviewLog(Base):
    """
    Explicit, auditable record for every human review decision (Tamil gate, English review, Render review).
    Stores script_hash to invalidate review upon script edits, and explicit degraded override audit trail.
    """
    __tablename__ = "review_log"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    episode_variant_id = Column(String(36), ForeignKey("episode_variants.id", ondelete="RESTRICT"), nullable=False)
    stage = Column(String(30), nullable=False)  # 'script_review', 'tamil_review', 'english_review', 'render_review'
    reviewer = Column(String(100), nullable=False)
    decision = Column(String(20), nullable=False)  # 'approved', 'rejected', 'changes_requested'
    notes = Column(Text, nullable=True)
    script_hash = Column(String(64), nullable=True)
    degraded_override = Column(Boolean, nullable=False, default=False)
    override_reason = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("stage IN ('script_review', 'tamil_review', 'english_review', 'render_review')", name="check_review_stage"),
        CheckConstraint("decision IN ('approved', 'rejected', 'changes_requested')", name="check_review_decision"),
    )

    variant = relationship("EpisodeVariant", back_populates="review_logs")
