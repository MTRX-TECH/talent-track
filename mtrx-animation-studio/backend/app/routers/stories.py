"""
MTRX Animation Studio - Stories Router
Provides CRUD for stories and versioned Story Bibles.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.story import Story, StoryBible
from app.schemas.story import StoryCreate, StoryResponse, StoryBibleCreate, StoryBibleResponse

router = APIRouter(prefix="/api/stories", tags=["Stories"])

@router.get("", response_model=List[StoryResponse])
def list_stories(db: Session = Depends(get_db)):
    return db.query(Story).filter(Story.is_archived == False).all()

@router.post("", response_model=StoryResponse, status_code=status.HTTP_201_CREATED)
def create_story(story_in: StoryCreate, db: Session = Depends(get_db)):
    story = Story(
        title=story_in.title,
        description=story_in.description,
        genre=story_in.genre,
        visual_style=story_in.visual_style,
        primary_language=story_in.primary_language,
        target_episodes=story_in.target_episodes,
        weekly_batch_id=story_in.weekly_batch_id
    )
    db.add(story)
    db.commit()
    db.refresh(story)

    # If initial bible supplied, create version 1
    if story_in.bible:
        bible = StoryBible(
            story_id=story.id,
            version=1,
            world_rules=story_in.bible.world_rules,
            forbidden_tropes=story_in.bible.forbidden_tropes,
            visual_style_guide=story_in.bible.visual_style_guide,
            is_locked=False
        )
        db.add(bible)
        db.commit()
        db.refresh(story)

    return story

@router.get("/{story_id}", response_model=StoryResponse)
def get_story(story_id: str, db: Session = Depends(get_db)):
    story = db.query(Story).filter(Story.id == story_id, Story.is_archived == False).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    return story

@router.post("/{story_id}/bibles", response_model=StoryBibleResponse)
def add_story_bible_version(story_id: str, bible_in: StoryBibleCreate, db: Session = Depends(get_db)):
    story = db.query(Story).filter(Story.id == story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")

    # Find highest version
    latest = db.query(StoryBible).filter(StoryBible.story_id == story_id).order_by(StoryBible.version.desc()).first()
    next_ver = (latest.version + 1) if latest else 1

    new_bible = StoryBible(
        story_id=story_id,
        version=next_ver,
        world_rules=bible_in.world_rules,
        forbidden_tropes=bible_in.forbidden_tropes,
        visual_style_guide=bible_in.visual_style_guide,
        is_locked=False
    )
    db.add(new_bible)
    db.commit()
    db.refresh(new_bible)
    return new_bible


@router.post("/{story_id}/generate-arc")
def generate_story_arc(story_id: str, db: Session = Depends(get_db)):
    from app.services.story_service import StoryService
    svc = StoryService(db)
    try:
        episodes = svc.generate_7_episode_arc(story_id)
        return {
            "story_id": story_id,
            "episodes_generated": len(episodes),
            "episodes": [{"id": e.id, "episode_number": e.episode_number, "title": e.title} for e in episodes]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

