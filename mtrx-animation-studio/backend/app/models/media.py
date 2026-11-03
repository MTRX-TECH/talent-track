"""
MTRX Animation Studio - Media Asset Models
Tracks Audio Tracks, Subtitle Files, and Rendered Video outputs with SHA256 asset hashing and supersession marks.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base

def gen_uuid() -> str:
    return str(uuid.uuid4())

class AudioTrack(Base):
    __tablename__ = "audio_tracks"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    episode_variant_id = Column(String(36), ForeignKey("episode_variants.id", ondelete="RESTRICT"), nullable=False)
    scene_id = Column(String(36), ForeignKey("scenes.id", ondelete="SET NULL"), nullable=True)
    source_type = Column(String(30), nullable=False)  # 'piper_tts', 'edge_tts', 'imported'
    file_path = Column(String(500), nullable=False)
    duration_seconds = Column(Float, nullable=False)
    sample_rate = Column(Integer, nullable=False, default=44100)
    asset_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("source_type IN ('piper_tts', 'edge_tts', 'gtts', 'imported')", name="check_audio_source"),
    )

    variant = relationship("EpisodeVariant", back_populates="audio_tracks")

class Subtitle(Base):
    __tablename__ = "subtitles"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    episode_variant_id = Column(String(36), ForeignKey("episode_variants.id", ondelete="RESTRICT"), unique=True, nullable=False)
    srt_path = Column(String(500), nullable=False)
    ass_path = Column(String(500), nullable=False)
    reference_frame_hash = Column(String(64), nullable=True)  # Visual perceptual reference hash
    native_reviewed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    variant = relationship("EpisodeVariant", back_populates="subtitles")

class VideoRender(Base):
    __tablename__ = "video_renders"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    episode_variant_id = Column(String(36), ForeignKey("episode_variants.id", ondelete="RESTRICT"), nullable=False)
    file_path = Column(String(500), nullable=False)
    width = Column(Integer, nullable=False, default=1080)
    height = Column(Integer, nullable=False, default=1920)
    duration_seconds = Column(Float, nullable=False)
    fps = Column(Integer, nullable=False, default=30)
    video_codec = Column(String(20), nullable=False, default="h264")
    audio_codec = Column(String(20), nullable=False, default="aac")
    file_size_bytes = Column(Integer, nullable=False)
    asset_hash = Column(String(64), nullable=False)  # SHA256 of final MP4
    is_validated = Column(Boolean, nullable=False, default=False)
    validation_report = Column(Text, nullable=True)  # ffprobe validation log
    superseded_at = Column(DateTime, nullable=True)  # Set when a newer render of the same variant is produced
    rendered_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    variant = relationship("EpisodeVariant", back_populates="video_renders")
    publishing_jobs = relationship("PublishingQueue", back_populates="video_render")
