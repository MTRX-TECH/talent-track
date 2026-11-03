"""
MTRX Animation Studio - Story & Bible Models
Includes versioned Story Bible with locking, Weekly Batches, and DB-level Story entities.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, Date, ForeignKey, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base

def gen_uuid() -> str:
    return str(uuid.uuid4())

class WeeklyBatch(Base):
    __tablename__ = "weekly_batches"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    batch_number = Column(Integer, unique=True, nullable=False)
    week_start_date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False, default="planned")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("status IN ('planned', 'in_production', 'completed', 'archived')", name="check_batch_status"),
    )

    stories = relationship("Story", back_populates="weekly_batch")

class Story(Base):
    __tablename__ = "stories"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    weekly_batch_id = Column(String(36), ForeignKey("weekly_batches.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), nullable=False)
    genre = Column(String(50), nullable=False)
    visual_style = Column(String(50), nullable=False)
    primary_language = Column(String(5), nullable=False, default="ta")
    target_episodes = Column(Integer, nullable=False, default=7)
    status = Column(String(20), nullable=False, default="active")
    is_archived = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("status IN ('active', 'completed', 'archived')", name="check_story_status"),
        CheckConstraint("primary_language IN ('ta', 'en')", name="check_story_lang"),
    )

    weekly_batch = relationship("WeeklyBatch", back_populates="stories")
    bibles = relationship("StoryBible", back_populates="story", cascade="all, delete-orphan")
    characters = relationship("Character", back_populates="story")
    episodes = relationship("Episode", back_populates="story")
    plot_threads = relationship("PlotThread", back_populates="story")
    relationships = relationship("CharacterRelationship", back_populates="story")

class StoryBible(Base):
    __tablename__ = "story_bibles"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    story_id = Column(String(36), ForeignKey("stories.id", ondelete="RESTRICT"), nullable=False)
    version = Column(Integer, nullable=False, default=1)
    world_rules = Column(String(2000), nullable=False)
    forbidden_tropes = Column(String(1000), nullable=True)
    visual_style_guide = Column(String(1500), nullable=False)
    is_locked = Column(Boolean, nullable=False, default=False)
    locked_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("story_id", "version", name="uq_story_bible_version"),
    )

    story = relationship("Story", back_populates="bibles")
