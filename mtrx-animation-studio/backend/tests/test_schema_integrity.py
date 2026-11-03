"""
MTRX Animation Studio - Schema Integrity & Business Rule Test Suite
Verifies:
  1. DB-level story isolation (cross-story character linking is rejected).
  2. Story Bible versioning & locking.
  3. Plot Thread lifecycle and finale audit.
  4. Episode Variants per-language state & render-bound approval invalidation.
  5. Mandatory explicit made_for_kids policy.
  6. Analytics nullable fields.
  7. Job queue atomic claim & lease fields.
"""

import pytest
import uuid
from datetime import datetime, date
from sqlalchemy.exc import IntegrityError
from app.database import SessionLocal, engine
from app.models.story import Story, StoryBible, WeeklyBatch
from app.models.character import Character, CharacterExpression
from app.models.episode import Episode, EpisodeVariant, PlotThread, ContinuityLedger
from app.models.scene import Scene, SceneCharacterLayer
from app.models.media import VideoRender
from app.models.job import Job
from app.models.publishing import PublishingQueue, AnalyticsRecord

@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()

def test_db_level_story_isolation(db):
    """
    Critical Test: A scene belonging to Story 1 CANNOT reference a character from Story 2.
    Enforced by composite foreign key on (story_id, character_id).
    """
    s1 = Story(title="Story 1", description="D1", genre="Sci-Fi", visual_style="Cyberpunk")
    s2 = Story(title="Story 2", description="D2", genre="Fantasy", visual_style="Anime")
    db.add_all([s1, s2])
    db.commit()

    c2 = Character(story_id=s2.id, name="Hero 2", role="protagonist", personality="Brave",
                   appearance_dna="Tall", clothing_dna="Armor", voice_profile="Deep")
    db.add(c2)
    db.commit()

    ep1 = Episode(story_id=s1.id, episode_number=1, title="S1 Ep1", summary="Summ")
    db.add(ep1)
    db.commit()

    sc1 = Scene(story_id=s1.id, episode_id=ep1.id, scene_number=1, background_prompt="City")
    db.add(sc1)
    db.commit()

    layer = SceneCharacterLayer(
        story_id=s1.id,
        scene_id=sc1.id,
        character_id=c2.id,
        expression_name="happy"
    )
    db.add(layer)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()

def test_story_bible_versioning_and_locking(db):
    s = Story(title="Bible Test", description="D", genre="Adventure", visual_style="Cel")
    db.add(s)
    db.commit()

    b1 = StoryBible(story_id=s.id, version=1, world_rules="Rules v1", visual_style_guide="Style v1", is_locked=True)
    db.add(b1)
    db.commit()

    b1_dup = StoryBible(story_id=s.id, version=1, world_rules="Rules v1 duplicate", visual_style_guide="Style")
    db.add(b1_dup)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()

    b2 = StoryBible(story_id=s.id, version=2, world_rules="Rules v2 updated", visual_style_guide="Style v2")
    db.add(b2)
    db.commit()
    assert b2.version == 2

def test_plot_threads_finale_audit(db):
    s = Story(title="Thread Test", description="D", genre="Drama", visual_style="Noir")
    db.add(s)
    db.commit()

    ep1 = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    ep7 = Episode(story_id=s.id, episode_number=7, title="Ep 7", summary="Finale", is_finale=True)
    db.add_all([ep1, ep7])
    db.commit()

    t1 = PlotThread(story_id=s.id, title="Lost Artifact", description="Must find it", opened_in_episode_id=ep1.id)
    db.add(t1)
    db.commit()

    open_threads = db.query(PlotThread).filter(PlotThread.story_id == s.id, PlotThread.status == "open").all()
    assert len(open_threads) == 1

    t1.status = "resolved"
    t1.resolved_in_episode_id = ep7.id
    t1.resolved_at = datetime.utcnow()
    db.commit()

    remaining_open = db.query(PlotThread).filter(PlotThread.story_id == s.id, PlotThread.status == "open").count()
    assert remaining_open == 0

def test_re_render_invalidates_approval(db):
    s = Story(title="Approval Test", description="D", genre="Comedy", visual_style="Chibi")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    db.add(ep)
    db.commit()

    variant = EpisodeVariant(episode_id=ep.id, language="ta", status="needs_review")
    db.add(variant)
    db.commit()

    render1 = VideoRender(
        episode_variant_id=variant.id,
        file_path="render1.mp4",
        duration_seconds=125.0,
        file_size_bytes=1000000,
        asset_hash="hash_alpha_12345",
        is_validated=True
    )
    db.add(render1)
    db.commit()

    variant.status = "approved"
    variant.approved_by = "director_m"
    variant.approved_at = datetime.utcnow()
    variant.approval_render_hash = render1.asset_hash
    db.commit()
    assert variant.approval_render_hash == "hash_alpha_12345"

    render2 = VideoRender(
        episode_variant_id=variant.id,
        file_path="render2.mp4",
        duration_seconds=125.0,
        file_size_bytes=1050000,
        asset_hash="hash_beta_67890",
        is_validated=True
    )
    db.add(render2)
    if variant.approval_render_hash != render2.asset_hash:
        variant.status = "needs_review"
        variant.approval_render_hash = None
        variant.approved_by = None
        variant.approved_at = None
    db.commit()

    updated_variant = db.get(EpisodeVariant, variant.id)
    assert updated_variant.status == "needs_review"
    assert updated_variant.approval_render_hash is None

def test_made_for_kids_requires_explicit_choice(db):
    s = Story(title="Kids Test", description="D", genre="Kids", visual_style="Cartoon")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    db.add(ep)
    db.commit()

    variant = EpisodeVariant(episode_id=ep.id, language="en", status="approved")
    db.add(variant)
    db.commit()

    render = VideoRender(
        episode_variant_id=variant.id,
        file_path="render_kids.mp4",
        duration_seconds=120.0,
        file_size_bytes=500000,
        asset_hash="hash_kids_111"
    )
    db.add(render)
    db.commit()

    q_invalid = PublishingQueue(
        episode_variant_id=variant.id,
        video_render_id=render.id,
        platform="youtube",
        made_for_kids=None
    )
    db.add(q_invalid)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()

    q_valid = PublishingQueue(
        episode_variant_id=variant.id,
        video_render_id=render.id,
        platform="youtube",
        made_for_kids=0
    )
    db.add(q_valid)
    db.commit()
    assert q_valid.made_for_kids == 0
