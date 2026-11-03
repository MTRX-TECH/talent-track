"""
MTRX Animation Studio - Episodes, Variants, Scenes & Reviews Router
Handles 7-episode progression, scene generation, video rendering, and review gates.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.episode import Episode, EpisodeVariant, PlotThread
from app.models.scene import Scene
from app.models.media import VideoRender
from app.models.story import Story
from app.schemas.episode import (
    EpisodeCreate, EpisodeResponse, PlotThreadCreate, PlotThreadResponse,
    SceneResponse, SceneImageReplaceRequest, ReviewCreate, ReviewResponse,
    VideoRenderResponse
)
from app.services.story_service import StoryService
from app.services.pipeline_service import PipelineService
from app.services.review_service import ReviewService
from app.services.script_import_service import ScriptImportService, ScriptImportPayload

router = APIRouter(prefix="/api/episodes", tags=["Episodes"])


@router.get("", response_model=List[EpisodeResponse])
def list_episodes(story_id: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Episode).filter(Episode.is_archived == False)
    if story_id:
        query = query.filter(Episode.story_id == story_id)
    return query.order_by(Episode.episode_number.asc()).all()


@router.post("", response_model=EpisodeResponse, status_code=status.HTTP_201_CREATED)
def create_episode(ep_in: EpisodeCreate, db: Session = Depends(get_db)):
    story = db.query(Story).filter(Story.id == ep_in.story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")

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
        summary=ep_in.summary or ep_in.synopsis or "",
        is_finale=(ep_in.episode_number == 7)
    )
    db.add(ep)
    db.commit()
    db.refresh(ep)

    var_ta = EpisodeVariant(episode_id=ep.id, language="ta", status="tamil_review_pending")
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


@router.post("/{episode_id}/generate-scenes", response_model=List[SceneResponse])
def generate_episode_scenes(episode_id: str, db: Session = Depends(get_db)):
    ep = db.query(Episode).filter(Episode.id == episode_id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Episode not found")

    svc = StoryService(db)
    scenes = svc.generate_scenes_for_episode(ep.story_id, ep.id)
    return scenes


@router.get("/{episode_id}/scenes", response_model=List[SceneResponse])
def list_episode_scenes(episode_id: str, db: Session = Depends(get_db)):
    return db.query(Scene).filter(
        Scene.episode_id == episode_id
    ).order_by(Scene.scene_number.asc()).all()


@router.post("/scenes/{scene_id}/replace-image", response_model=SceneResponse)
def replace_scene_image(scene_id: str, req: SceneImageReplaceRequest, db: Session = Depends(get_db)):
    svc = PipelineService(db)
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    if req.image_path:
        scene = svc.replace_scene_image(scene_id, req.image_path)
    elif req.new_prompt:
        scene.background_prompt = req.new_prompt
        # Trigger background generation for this new prompt
        from app.engines.image import get_image_adapter
        adapter = get_image_adapter()
        res = adapter.generate_scene_background(
            prompt=req.new_prompt,
            output_path=f"C:/mtrx-studio/storage/scenes/{scene.story_id}/{scene.episode_id}/scene_{scene.scene_number:02d}_bg.png",
        )
        scene = svc.replace_scene_image(scene_id, res["output_path"])

    return scene


@router.post("/variants/{variant_id}/produce")
def produce_variant(variant_id: str, force_re_render: bool = False, db: Session = Depends(get_db)):
    svc = PipelineService(db)
    try:
        result = svc.produce_episode_variant(variant_id, force_re_render=force_re_render)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Production error: {str(e)}")


@router.post("/variants/{variant_id}/review", response_model=ReviewResponse)
def submit_variant_review(variant_id: str, review_in: ReviewCreate, db: Session = Depends(get_db)):
    svc = ReviewService(db)
    try:
        res = svc.submit_review(
            variant_id=variant_id,
            stage=review_in.stage,
            reviewer=review_in.reviewer,
            decision=review_in.decision,
            notes=review_in.notes,
            degraded_override=review_in.degraded_override,
            override_reason=review_in.override_reason,
        )
        # Fetch the newly created ReviewLog entry
        from app.models.episode import ReviewLog
        log_entry = db.query(ReviewLog).filter(
            ReviewLog.episode_variant_id == variant_id
        ).order_by(ReviewLog.created_at.desc()).first()
        return log_entry
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{episode_id}/import-script")
def import_episode_script(
    episode_id: str,
    payload: ScriptImportPayload,
    db: Session = Depends(get_db)
):
    """
    Imports pre-written or LLM-generated bilingual script into an episode.
    Strictly validates schema, camera motions, character bindings, and resets the Tamil Review Gate.
    """
    svc = ScriptImportService(db)
    try:
        res = svc.import_script(episode_id, payload)
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Script import failed: {str(e)}")


@router.get("/variants/{variant_id}/render", response_model=Optional[VideoRenderResponse])
def get_current_render(variant_id: str, db: Session = Depends(get_db)):
    render = db.query(VideoRender).filter(
        VideoRender.episode_variant_id == variant_id,
        VideoRender.is_current == True
    ).first()
    return render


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
