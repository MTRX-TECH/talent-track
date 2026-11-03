"""
MTRX Animation Studio - Model Registry
Registers all models for SQLAlchemy and Alembic migrations.
"""

from app.database import Base
from app.models.story import WeeklyBatch, Story, StoryBible
from app.models.character import Character, CharacterExpression, CharacterRelationship
from app.models.episode import Episode, EpisodeVariant, PlotThread, ContinuityLedger, ReviewLog
from app.models.scene import Scene, SceneCharacterLayer
from app.models.media import AudioTrack, Subtitle, VideoRender
from app.models.job import Job, ProviderRun
from app.models.publishing import (
    PublishingQueue, PublishMetadata, PublishAuditLog, OAuthToken,
    AnalyticsRecord, ChannelSnapshot
)

__all__ = [
    "Base",
    "WeeklyBatch",
    "Story",
    "StoryBible",
    "Character",
    "CharacterExpression",
    "CharacterRelationship",
    "Episode",
    "EpisodeVariant",
    "PlotThread",
    "ContinuityLedger",
    "ReviewLog",
    "Scene",
    "SceneCharacterLayer",
    "AudioTrack",
    "Subtitle",
    "VideoRender",
    "Job",
    "ProviderRun",
    "PublishingQueue",
    "PublishMetadata",
    "PublishAuditLog",
    "OAuthToken",
    "AnalyticsRecord",
    "ChannelSnapshot",
]
