"""
MTRX Animation Studio - Episodes & Variants Router
Manages 7-episode story progression, language variants, and plot threads.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.episode import Episode, EpisodeVariant, PlotThread
from app.models.story import Story
from app.schemas.episode import EpisodeCreate, EpisodeResponse, PlotThreadCreate, PlotThreadResponse

router = APIRouter(prefix="/api/episodes", tags=["Episodes"])

@router.get("", response_model=List[EpisodeResponse])
def list_episodes(story_id: str = None, db: Session = Depends(get_db)):
    query = db.query(Episode).filter(Episode.is_archived == False)
    if story_id:
        query = query.filter(Episode.story_id == story_id)
    return query.order_by(Episode.episode_number.asc()).all()

@router.post("", response_model=EpisodeResponse, status_code=status.HTTP_201_CREATED)
def create_episode(ep_in: EpisodeCreate, db: Session = Depends(get_db)):
    story = db.query(Story).filter(Story.id == ep_in.story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")

    # Check duplicate episode number
    existing = db.query(Episode).filter(
        Episode.story_id == ep_in.story_id,
        Episode.episode_number == ep_in.episode_number
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Episode {ep_in.episode_number} already exists for this story")

    ep = Episode(
        story_id=ep_in.story_id,
        episode_number=ep_in.episode_number,
        title=ep_in.title,
        summary=ep_in.summary,
        is_finale=(ep_in.episode_number == 7)
    )
    db.add(ep)
    db.commit()
    db.refresh(ep)

    # Initialize Tamil and English variants
    var_ta = EpisodeVariant(episode_id=ep.id, language="ta", status="draft")
    var_en = EpisodeVariant(episode_id=ep.id, language="en", status="draft")
    db.add_all([var_ta, var_en])
    db.commit()
    db.refresh(ep)

    return ep

@router.get("/{episode_id}", response_model=EpisodeResponse)
def get_episode(episode_id: str, db: Session = Depends(get_db)):
    ep = db.query(Episode).filter(Episode.id == episode_id, Episode.is_archived == False).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Episode not found")
    return ep

@router.get("/threads/{story_id}", response_model=List[PlotThreadResponse])
def list_plot_threads(story_id: str, db: Session = Depends(get_db)):
    return db.query(PlotThread).filter(PlotThread.story_id == story_id).all()

@router.post("/threads", response_model=PlotThreadResponse, status_code=status.HTTP_201_CREATED)
def create_plot_thread(thread_in: PlotThreadCreate, db: Session = Depends(get_db)):
    thread = PlotThread(
        story_id=thread_in.story_id,
        title=thread_in.title,
        description=thread_in.description,
        opened_in_episode_id=thread_in.opened_in_episode_id,
        status="open"
    )
    db.add(thread)
    db.commit()
    db.refresh(thread)
    return thread
