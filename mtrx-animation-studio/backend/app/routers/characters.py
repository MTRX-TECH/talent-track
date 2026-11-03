"""
MTRX Animation Studio - Characters Router
Manages characters and transparent expression cutout assets.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.character import Character, CharacterExpression
from app.models.story import Story
from app.schemas.character import CharacterCreate, CharacterResponse

router = APIRouter(prefix="/api/characters", tags=["Characters"])

@router.get("", response_model=List[CharacterResponse])
def list_characters(story_id: str = None, db: Session = Depends(get_db)):
    query = db.query(Character).filter(Character.is_archived == False)
    if story_id:
        query = query.filter(Character.story_id == story_id)
    return query.all()

@router.post("", response_model=CharacterResponse, status_code=status.HTTP_201_CREATED)
def create_character(char_in: CharacterCreate, db: Session = Depends(get_db)):
    story = db.query(Story).filter(Story.id == char_in.story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")

    char = Character(
        story_id=char_in.story_id,
        name=char_in.name,
        role=char_in.role,
        personality=char_in.personality,
        appearance_dna=char_in.appearance_dna,
        clothing_dna=char_in.clothing_dna,
        voice_profile=char_in.voice_profile
    )
    db.add(char)
    db.commit()
    db.refresh(char)
    return char

@router.get("/{char_id}", response_model=CharacterResponse)
def get_character(char_id: str, db: Session = Depends(get_db)):
    char = db.query(Character).filter(Character.id == char_id, Character.is_archived == False).first()
    if not char:
        raise HTTPException(status_code=404, detail="Character not found")
    return char
