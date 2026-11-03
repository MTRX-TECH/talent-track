"""
MTRX Animation Studio - Character & Expression Models
Implements locked character dossiers and transparent expression sets for deterministic compositing.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Boolean, DateTime, ForeignKey, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base

def gen_uuid() -> str:
    return str(uuid.uuid4())

class Character(Base):
    __tablename__ = "characters"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    story_id = Column(String(36), ForeignKey("stories.id", ondelete="RESTRICT"), nullable=False)
    name = Column(String(100), nullable=False)
    role = Column(String(50), nullable=False)  # protagonist, antagonist, supporting
    personality = Column(String(500), nullable=False)
    appearance_dna = Column(String(1000), nullable=False)
    clothing_dna = Column(String(1000), nullable=False)
    voice_profile = Column(String(100), nullable=False)
    is_archived = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("role IN ('protagonist', 'antagonist', 'supporting', 'minor')", name="check_character_role"),
        UniqueConstraint("story_id", "id", name="uq_character_story_id"),
    )

    story = relationship("Story", back_populates="characters")
    expressions = relationship("CharacterExpression", back_populates="character", cascade="all, delete-orphan")

class CharacterExpression(Base):
    __tablename__ = "character_expressions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    character_id = Column(String(36), ForeignKey("characters.id", ondelete="RESTRICT"), nullable=False)
    expression_name = Column(String(30), nullable=False)
    png_file_path = Column(String(500), nullable=False)
    asset_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("expression_name IN ('neutral', 'happy', 'angry', 'sad', 'surprised', 'talking')", name="check_expression_name"),
        UniqueConstraint("character_id", "expression_name", name="uq_char_expression"),
    )

    character = relationship("Character", back_populates="expressions")
