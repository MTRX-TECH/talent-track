"""
MTRX Animation Studio - Triggers, Constraints & Quality Gates Verification Suite
Verifies:
  1. Append-only triggers on publish_audit_log (UPDATE and DELETE disallowed).
  2. Story Bible lock trigger (UPDATE disallowed when is_locked = 1).
  3. Job queue partial unique index uq_jobs_active.
  4. Tamil Review Gate strict stage enforcement (tamil_review required, generic script_review rejected).
  5. Tamil Review Gate order enforcement (latest decision governs).
  6. Tamil Review Gate script hash binding (editing script invalidates approval).
  7. Language-scoped approval invalidation (English edit leaves Tamil approved; visual edit invalidates both).
  8. Degraded approval requires explicit degraded_override=True and non-empty override_reason.
"""

import pytest
import uuid
from datetime import datetime
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError

from app.database import SessionLocal
from app.models.story import Story, StoryBible
from app.models.episode import Episode, EpisodeVariant, ReviewLog
from app.models.scene import Scene
from app.models.character import Character, CharacterExpression
from app.models.media import VideoRender
from app.models.job import Job
from app.models.publishing import PublishingQueue, PublishAuditLog
from app.services.review_service import ReviewService
from app.services.pipeline_service import PipelineService, ReviewGateBlockedError
from app.engines.image.local import LocalMockImageAdapter


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()


def test_audit_log_triggers_reject_update_and_delete(db):
    """Verifies publish_audit_log triggers prevent any UPDATE or DELETE operations."""
    s = Story(title="Audit Trigger Story", description="Desc", genre="Drama", visual_style="Realistic")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="Summ")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(episode_id=ep.id, language="en", status="approved")
    db.add(var)
    db.commit()

    rnd = VideoRender(
        episode_variant_id=var.id,
        file_path="rnd.mp4",
        asset_hash="rnd_hash_001",
        duration_seconds=120.0,
        file_size_bytes=1000
    )
    db.add(rnd)
    db.commit()

    q = PublishingQueue(
        episode_variant_id=var.id,
        video_render_id=rnd.id,
        platform="manual",
        status="queued",
        made_for_kids=0
    )
    db.add(q)
    db.commit()

    audit = PublishAuditLog(
        publishing_job_id=q.id,
        episode_variant_id=var.id,
        platform="manual",
        action="scheduled",
        actor="test_runner"
    )
    db.add(audit)
    db.commit()

    # 1. UPDATE must be rejected by trigger audit_no_update
    audit.action = "tampered_action"
    with pytest.raises(DBAPIError) as exc_info:
        db.commit()
    assert "publish_audit_log is append-only" in str(exc_info.value)
    db.rollback()

    # 2. DELETE must be rejected by trigger audit_no_delete
    db_audit = db.get(PublishAuditLog, audit.id)
    db.delete(db_audit)
    with pytest.raises(DBAPIError) as exc_info_del:
        db.commit()
    assert "publish_audit_log is append-only" in str(exc_info_del.value)
    db.rollback()


def test_bible_lock_trigger_rejects_update(db):
    """Verifies story_bibles trigger prevents UPDATE when is_locked = 1."""
    s = Story(title="Bible Lock Trigger Story", description="Desc", genre="SciFi", visual_style="Cyberpunk")
    db.add(s)
    db.commit()

    bible = StoryBible(
        story_id=s.id,
        version=1,
        world_rules="Immutable world laws",
        visual_style_guide="Dark neon palette",
        is_locked=True
    )
    db.add(bible)
    db.commit()

    # Attempt to modify locked bible
    bible.world_rules = "Changed world laws"
    with pytest.raises(DBAPIError) as exc_info:
        db.commit()
    assert "Story Bible version is locked" in str(exc_info.value)
    db.rollback()


def test_duplicate_active_job_fails_partial_index(db):
    """Verifies partial unique index uq_jobs_active prevents duplicate active jobs."""
    job1 = Job(
        job_type="video_render",
        entity_type="episode_variant",
        entity_id="variant_active_123",
        payload_json="{}",
        input_hash="hash_identical_456",
        status="queued"
    )
    db.add(job1)
    db.commit()

    # A second job with same (job_type, entity_id, input_hash) in 'running' status must violate partial index
    job2 = Job(
        job_type="video_render",
        entity_type="episode_variant",
        entity_id="variant_active_123",
        payload_json="{}",
        input_hash="hash_identical_456",
        status="running"
    )
    db.add(job2)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()

    # If first job completes, a subsequent job CAN be queued
    job_to_complete = db.query(Job).filter(Job.id == job1.id).first()
    job_to_complete.status = "completed"
    db.commit()

    job_new = Job(
        job_type="video_render",
        entity_type="episode_variant",
        entity_id="variant_active_123",
        payload_json="{}",
        input_hash="hash_identical_456",
        status="queued"
    )
    db.add(job_new)
    db.commit()
    assert job_new.status == "queued"


def test_tamil_gate_requires_tamil_stage_not_generic(db):
    """Tamil Gate must reject generic script_review; only stage=='tamil_review' passes."""
    s = Story(title="Gate Test 1", description="Desc", genre="Folklore", visual_style="Chibi")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="Summary")
    db.add(ep)
    db.commit()

    sc = Scene(
        story_id=s.id,
        episode_id=ep.id,
        scene_number=1,
        narration_text_ta="வணக்கம் நண்பர்களே.",
        background_prompt="Tamil village"
    )
    db.add(sc)
    db.commit()

    var_ta = EpisodeVariant(episode_id=ep.id, language="ta", status="tamil_review_pending")
    db.add(var_ta)
    db.commit()

    # Submit generic script_review
    review_svc = ReviewService(db)
    review_svc.submit_review(
        variant_id=var_ta.id,
        stage="script_review",
        reviewer="GenericReviewer",
        decision="approved"
    )

    pipeline = PipelineService(
        db,
        image_adapter=LocalMockImageAdapter(),
    )

    with pytest.raises(ReviewGateBlockedError) as exc_info:
        pipeline.produce_episode_variant(var_ta.id)
    assert "tamil_review" in str(exc_info.value)


def test_tamil_gate_rejects_if_latest_review_is_rejected(db):
    """Tamil Gate must check the LATEST review. If approved then rejected, must block."""
    s = Story(title="Gate Test 2", description="Desc", genre="Folklore", visual_style="Chibi")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="Summary")
    db.add(ep)
    db.commit()

    sc = Scene(
        story_id=s.id,
        episode_id=ep.id,
        scene_number=1,
        narration_text_ta="வணக்கம் காவ்யா.",
        background_prompt="Forest"
    )
    db.add(sc)
    db.commit()

    var_ta = EpisodeVariant(episode_id=ep.id, language="ta", status="tamil_review_pending")
    db.add(var_ta)
    db.commit()

    review_svc = ReviewService(db)
    # First: approved
    review_svc.submit_review(
        variant_id=var_ta.id,
        stage="tamil_review",
        reviewer="TamilExpert1",
        decision="approved"
    )

    # Second: subsequent review rejects due to pronunciation flaw
    review_svc.submit_review(
        variant_id=var_ta.id,
        stage="tamil_review",
        reviewer="TamilExpert2",
        decision="rejected",
        notes="Mispronounced word in line 1"
    )

    pipeline = PipelineService(
        db,
        image_adapter=LocalMockImageAdapter(),
    )

    with pytest.raises(ReviewGateBlockedError) as exc_info:
        pipeline.produce_episode_variant(var_ta.id)
    assert "rejected" in str(exc_info.value).lower()


def test_tamil_gate_invalidates_if_script_edited_after_review(db):
    """Tamil Gate must block if the script was modified after human review approval."""
    s = Story(title="Gate Test 3", description="Desc", genre="Folklore", visual_style="Chibi")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="Summary")
    db.add(ep)
    db.commit()

    sc = Scene(
        story_id=s.id,
        episode_id=ep.id,
        scene_number=1,
        narration_text_ta="அசல் உரை.",
        background_prompt="Temple"
    )
    db.add(sc)
    db.commit()

    var_ta = EpisodeVariant(episode_id=ep.id, language="ta", status="tamil_review_pending")
    db.add(var_ta)
    db.commit()

    review_svc = ReviewService(db)
    review_svc.submit_review(
        variant_id=var_ta.id,
        stage="tamil_review",
        reviewer="TamilExpert1",
        decision="approved"
    )

    pipeline = PipelineService(
        db,
        image_adapter=LocalMockImageAdapter(),
    )

    # Now someone edits the script after approval!
    pipeline.update_scene_script(scene_id=sc.id, narration_text_ta="மாற்றப்பட்ட புதிய உரை.")

    with pytest.raises(ReviewGateBlockedError) as exc_info:
        pipeline.produce_episode_variant(var_ta.id)
    assert "modified after review" in str(exc_info.value).lower()


def test_language_scoped_invalidation(db):
    """
    Editing English script invalidates ONLY the English variant.
    Tamil variant remains approved with valid render hash.
    Visual changes invalidate BOTH variants.
    """
    s = Story(title="Scoped Invalidation Story", description="Desc", genre="Adventure", visual_style="Cel")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    db.add(ep)
    db.commit()

    sc = Scene(
        story_id=s.id,
        episode_id=ep.id,
        scene_number=1,
        background_prompt="Mountain",
        narration_text_ta="தமிழ் உரை",
        narration_text_en="English narration"
    )
    db.add(sc)
    db.commit()

    var_ta = EpisodeVariant(
        episode_id=ep.id,
        language="ta",
        status="approved",
        approved_by="Reviewer_TA",
        approval_render_hash="hash_ta_valid"
    )
    var_en = EpisodeVariant(
        episode_id=ep.id,
        language="en",
        status="approved",
        approved_by="Reviewer_EN",
        approval_render_hash="hash_en_valid"
    )
    db.add_all([var_ta, var_en])
    db.commit()

    pipeline = PipelineService(db)

    # 1. Update ONLY English narration
    pipeline.update_scene_script(scene_id=sc.id, narration_text_en="Modified English narration")

    db.refresh(var_ta)
    db.refresh(var_en)

    # English MUST be invalidated
    assert var_en.status == "needs_review"
    assert var_en.approval_render_hash is None

    # Tamil MUST REMAIN APPROVED
    assert var_ta.status == "approved"
    assert var_ta.approval_render_hash == "hash_ta_valid"

    # 2. Visual change (background image replaced) MUST invalidate both variants
    pipeline.replace_scene_image(scene_id=sc.id, new_image_path="new_bg.png")

    db.refresh(var_ta)
    db.refresh(var_en)

    # Now BOTH are invalidated
    assert var_ta.status == "needs_review"
    assert var_ta.approval_render_hash is None
    assert var_en.status == "needs_review"


def test_degraded_approval_requires_explicit_override_and_reason(db):
    """
    Approving a degraded variant requires explicit degraded_override=True
    and a non-empty override_reason.
    """
    s = Story(title="Degraded Story", description="Desc", genre="SciFi", visual_style="Retro")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(
        episode_id=ep.id,
        language="en",
        status="needs_review",
        degraded=True,
        degraded_reason="Pollinations fallback used"
    )
    db.add(var)
    db.commit()

    render = VideoRender(
        episode_variant_id=var.id,
        file_path="render_test.mp4",
        asset_hash="render_hash_xyz",
        duration_seconds=120.0,
        file_size_bytes=1000,
        is_validated=True
    )
    db.add(render)
    db.commit()

    review_svc = ReviewService(db)

    # 1. Approval without override flag must fail
    with pytest.raises(ValueError) as exc1:
        review_svc.submit_review(
            variant_id=var.id,
            stage="render_review",
            reviewer="Director",
            decision="approved",
            degraded_override=False
        )
    assert "degraded" in str(exc1.value).lower()

    # 2. Approval with override flag but empty reason must fail
    with pytest.raises(ValueError) as exc2:
        review_svc.submit_review(
            variant_id=var.id,
            stage="render_review",
            reviewer="Director",
            decision="approved",
            degraded_override=True,
            override_reason=""
        )
    assert "override_reason" in str(exc2.value).lower()

    # 3. Approval with explicit override flag and non-empty reason succeeds
    res = review_svc.submit_review(
        variant_id=var.id,
        stage="render_review",
        reviewer="Director",
        decision="approved",
        degraded_override=True,
        override_reason="Human director inspected Pollinations background and verified quality"
    )
    assert res["status"] == "approved"
    assert res["approved_render_hash"] == "render_hash_xyz"
    assert res["degraded_override"] is True
    assert "inspected" in res["override_reason"]
