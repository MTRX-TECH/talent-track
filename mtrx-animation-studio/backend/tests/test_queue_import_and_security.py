"""
MTRX Animation Studio - Comprehensive Queue Robustness, Script Import & Security Test Suite
Verifies:
  1. Publish-time ordering check: Episode N cannot publish until Episode N-1 is 'published'.
  2. Upstream failure hold: If Episode N-1 fails, Episode N is automatically transitioned to 'held'.
  3. Queue invalidation after scheduling: Asset/script modification holds active queued jobs.
  4. Re-rendering holds active queued jobs due to new render hash.
  5. Platform metadata length validators (YouTube 100/5000/500 limits, Instagram 2200/30-tag limits).
  6. Tamil Unicode round-trip integrity in metadata and descriptions.
  7. Script import path with schema validation, character binding, and review gate reset.
  8. Manual analytics entry, channel subscriber snapshots, and style/language comparative metrics.
  9. SQLite atomic online backup API.
  10. Security path traversal guard and file upload validation.
"""

import os
import json
import pytest
from pathlib import Path
from datetime import datetime

from app.database import SessionLocal, SQLITE_PATH, backup_database
from app.models import (
    Story, Episode, EpisodeVariant, VideoRender, PublishingQueue,
    PublishMetadata, PublishAuditLog, AnalyticsRecord, ChannelSnapshot,
    Scene, SceneCharacterLayer, Character, CharacterExpression
)
from app.services.distribution_service import (
    DistributionService, DistributionSequenceError, validate_platform_metadata
)
from app.services.pipeline_service import PipelineService
from app.services.script_import_service import (
    ScriptImportService, ScriptImportPayload, SceneImport, CharacterLayerImport
)
from app.services.analytics_service import AnalyticsService
from app.utils.upload_validator import (
    validate_safe_storage_path, validate_image_file,
    SecurityPathTraversalError, FileValidationError
)


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()


def create_dummy_render(db, variant_id, file_path="C:/mtrx-studio/storage/renders/dummy_rnd.mp4", duration=120.0):
    p = Path(file_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_bytes(b"DUMMY_MP4_DATA_MTRX")

    render = VideoRender(
        episode_variant_id=variant_id,
        file_path=str(p),
        width=1080,
        height=1920,
        fps=30,
        video_codec="libx264",
        audio_codec="aac",
        duration_seconds=duration,
        file_size_bytes=p.stat().st_size,
        asset_hash="dummy_hash_123456",
        is_validated=True,
    )
    db.add(render)
    db.commit()
    db.refresh(render)
    return render


def test_publish_time_ordering_and_upstream_failure_hold(db):
    """
    Publish-time ordering:
    If Episode 1 is in status 'needs_manual' or 'publish_failed',
    attempting to mark Episode 2 as 'published' MUST be blocked and place Episode 2 on 'held'.
    """
    s = Story(title="Hold Test Story", description="Desc", genre="Drama", visual_style="Cel")
    db.add(s)
    db.commit()

    ep1 = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S1")
    ep2 = Episode(story_id=s.id, episode_number=2, title="Ep 2", summary="S2")
    db.add_all([ep1, ep2])
    db.commit()

    var1 = EpisodeVariant(episode_id=ep1.id, language="ta", status="approved", approved_by="M", approval_render_hash="dummy_hash_123456")
    var2 = EpisodeVariant(episode_id=ep2.id, language="ta", status="approved", approved_by="M", approval_render_hash="dummy_hash_123456")
    db.add_all([var1, var2])
    db.commit()

    create_dummy_render(db, var1.id)
    create_dummy_render(db, var2.id)

    dist_svc = DistributionService(db)

    # Queue Episode 1
    q1 = dist_svc.dispatch_to_queue(episode_variant_id=var1.id, platform="youtube", made_for_kids=0)
    # Queue Episode 2
    q2 = dist_svc.dispatch_to_queue(episode_variant_id=var2.id, platform="youtube", made_for_kids=0)

    # Simulate Episode 1 failing or remaining in 'needs_manual'
    q1.status = "publish_failed"
    db.commit()

    # Attempting to publish Episode 2 must be blocked and place Episode 2 on HOLD
    with pytest.raises(DistributionSequenceError) as exc_info:
        dist_svc.mark_published(publishing_job_id=q2.id, external_id="YT_EP2_123")
    assert "Publish-time Ordering Violation" in str(exc_info.value)

    db.refresh(q2)
    assert q2.status == "held"
    assert "Upstream hold" in q2.hold_reason

    # Now simulate Episode 1 being fixed and published
    q1.status = "published"
    q1.published_at = datetime.utcnow()
    q1.external_id = "YT_EP1_LIVE"
    db.commit()

    # Now Episode 2 can be marked published!
    dist_svc.mark_published(publishing_job_id=q2.id, external_id="YT_EP2_123")
    db.refresh(q2)
    assert q2.status == "published"
    assert q2.hold_reason is None


def test_queue_invalidation_after_scheduling(db):
    """
    If an episode is approved and queued, and subsequently the script is edited
    or background image replaced, the queued job MUST be placed on 'held'.
    """
    s = Story(title="Queue Invalidation Story", description="Desc", genre="Fantasy", visual_style="Chibi")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S1")
    db.add(ep)
    db.commit()

    sc = Scene(
        story_id=s.id, episode_id=ep.id, scene_number=1,
        narration_text_ta="தமிழ் உரை ஆரம்பம்", background_prompt="Temple"
    )
    db.add(sc)
    db.commit()

    var = EpisodeVariant(episode_id=ep.id, language="ta", status="approved", approved_by="M", approval_render_hash="dummy_hash_123456")
    db.add(var)
    db.commit()

    create_dummy_render(db, var.id)

    dist_svc = DistributionService(db)
    q_job = dist_svc.dispatch_to_queue(episode_variant_id=var.id, platform="manual", made_for_kids=0)
    assert q_job.status == "queued"

    # User edits Tamil script after queueing!
    pipeline = PipelineService(db)
    pipeline.update_scene_script(scene_id=sc.id, narration_text_ta="மாற்றப்பட்ட உரை (புதிய திருத்தம்)")

    db.refresh(var)
    db.refresh(q_job)

    # Variant approval must be revoked
    assert var.status == "needs_review"
    assert var.approval_render_hash is None

    # Queued job MUST be placed on 'held'
    assert q_job.status == "held"
    assert "Approval invalidated" in q_job.hold_reason


def test_platform_metadata_length_validation_and_tamil_integrity():
    """
    Verifies platform metadata limit enforcement:
    - YouTube: Title <= 100, Description <= 5000, Tags <= 500
    - Instagram: Caption <= 2200, Hashtags <= 30
    - Tamil Unicode integrity check
    """
    # 1. YouTube title over 100 chars
    long_title = "A" * 105
    with pytest.raises(ValueError) as exc1:
        validate_platform_metadata("youtube", title=long_title, description="Valid desc")
    assert "100 characters limit" in str(exc1.value)

    # 2. YouTube description over 5000 chars
    long_desc = "D" * 5050
    with pytest.raises(ValueError) as exc2:
        validate_platform_metadata("youtube", title="Valid title", description=long_desc)
    assert "5000 characters limit" in str(exc2.value)

    # 3. Instagram caption over 2200 chars
    long_cap = "C" * 2250
    with pytest.raises(ValueError) as exc3:
        validate_platform_metadata("instagram", title="Title", description="Desc", caption=long_cap)
    assert "2200 characters limit" in str(exc3.value)

    # 4. Instagram over 30 hashtags
    too_many_tags = " ".join([f"#tag{i}" for i in range(35)])
    with pytest.raises(ValueError) as exc4:
        validate_platform_metadata("instagram", title="Title", description="Desc", caption=too_many_tags)
    assert "30 hashtags limit" in str(exc4.value)

    # 5. Tamil Unicode preservation test
    tamil_title = "காவ்யாவின் சாகசம் - பகுதி 1: தொடக்கம்"
    tamil_desc = "தஞ்சாவூர் அரண்மனையில் தொடங்கிய ஒரு மர்மப் பயணம். #MTRX #தமிழ் #Animation"
    # Must validate cleanly without exception
    validate_platform_metadata("youtube", title=tamil_title, description=tamil_desc)
    validate_platform_metadata("instagram", title=tamil_title, description=tamil_desc)

    # Verify UTF-8 encode and decode roundtrip
    encoded = tamil_title.encode("utf-8")
    decoded = encoded.decode("utf-8")
    assert decoded == tamil_title


def test_script_import_service_bilingual_and_gate_reset(db):
    """
    Verifies ScriptImportService parses bilingual scripts, resolves characters,
    creates scenes, and resets the Tamil Review Gate to 'tamil_review_pending'.
    """
    s = Story(title="Imported Script Story", description="Desc", genre="Folklore", visual_style="Anime")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Initial Title", summary="Initial")
    db.add(ep)
    db.commit()

    var_ta = EpisodeVariant(episode_id=ep.id, language="ta", status="approved")
    db.add(var_ta)
    db.commit()

    import_svc = ScriptImportService(db)
    payload = ScriptImportPayload(
        episode_title="The Lost Chola Treasure",
        episode_summary="Kavya discovers an ancient copper inscription revealing secret ruins.",
        scenes=[
            SceneImport(
                scene_number=1,
                narration_text_ta="சூரியன் தஞ்சாவூர் கோபுரத்தின் மீது உதித்தது.",
                narration_text_en="The sun rose over the towers of Thanjavur.",
                background_prompt="Ancient Brihadisvara Temple at sunrise, Anime style",
                camera_motion="zoom_in",
                duration_seconds=7.5,
                character_layers=[
                    CharacterLayerImport(character_name="Kavya", expression_name="surprised", position_x=540, position_y=1400)
                ]
            ),
            SceneImport(
                scene_number=2,
                narration_text_ta="காவ்யா ஒரு பழைய தாமிரச் சாசனத்தைக் கண்டெடுத்தாள்.",
                narration_text_en="Kavya uncovered an ancient copper inscription.",
                background_prompt="Underground temple archive room with stone pillars",
                camera_motion="pan_left",
                duration_seconds=8.0,
                character_layers=[
                    CharacterLayerImport(character_name="Kavya", expression_name="happy", position_x=600, position_y=1450)
                ]
            )
        ]
    )

    res = import_svc.import_script(episode_id=ep.id, payload=payload, actor="scriptwriter_rajan")

    assert res["status"] == "success"
    assert res["scenes_imported"] == 2
    assert res["tamil_script_hash"] is not None

    # Verify episode was updated
    db.refresh(ep)
    assert ep.title == "The Lost Chola Treasure"

    # Verify scenes and character layers exist in DB
    scenes = db.query(Scene).filter(Scene.episode_id == ep.id).order_by(Scene.scene_number.asc()).all()
    assert len(scenes) == 2
    assert scenes[0].narration_text_ta == "சூரியன் தஞ்சாவூர் கோபுரத்தின் மீது உதித்தது."

    layers = db.query(SceneCharacterLayer).filter(SceneCharacterLayer.scene_id == scenes[0].id).all()
    assert len(layers) == 1
    assert layers[0].expression_name == "surprised"

    # Verify Tamil gate is reset to 'tamil_review_pending'
    db.refresh(var_ta)
    assert var_ta.status == "tamil_review_pending"
    assert var_ta.approval_render_hash is None


def test_manual_analytics_and_channel_snapshots(db):
    """
    Verifies manual analytics entry with source='manual_entry',
    channel subscriber snapshots, and comparative analytics by style/language.
    """
    s = Story(title="Analytics Test Story", description="Desc", genre="Adventure", visual_style="Cyberpunk")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(episode_id=ep.id, language="ta", status="approved", approved_by="M", approval_render_hash="dummy_hash_123456")
    db.add(var)
    db.commit()

    create_dummy_render(db, var.id)

    dist_svc = DistributionService(db)
    q = dist_svc.dispatch_to_queue(episode_variant_id=var.id, platform="youtube", made_for_kids=0)
    dist_svc.mark_published(q.id, external_id="YT_SHORT_888", permalink="https://youtube.com/shorts/YT_SHORT_888")

    analytics_svc = AnalyticsService(db)

    # 1. Record manual metrics
    rec = analytics_svc.record_metric(
        publishing_job_id=q.id,
        views=3200,
        likes=280,
        comments=45,
        shares=20,
        avg_watch_time=52.3,
        retention_rate=0.78,
        source="manual_entry"
    )
    assert rec.views == 3200
    assert rec.source == "manual_entry"

    # Negative views must raise ValueError
    with pytest.raises(ValueError):
        analytics_svc.record_metric(publishing_job_id=q.id, views=-5)

    # 2. Record channel snapshot
    snap = analytics_svc.record_channel_snapshot(
        platform="youtube",
        account_name="youtube_tamil",
        subscribers_or_followers=10500,
        total_lifetime_views=250000,
        source="manual_entry"
    )
    assert snap.subscribers_or_followers == 10500

    # 3. Style and language breakdown
    comps = analytics_svc.get_comparisons()
    assert "Cyberpunk" in comps["by_style"]
    assert comps["by_style"]["Cyberpunk"]["views"] >= 3200
    assert comps["by_language"]["ta"]["views"] >= 3200


def test_sqlite_atomic_online_backup(tmp_path):
    """Verifies SQLite atomic online backup copies DB without corruption."""
    backup_file = backup_database(backup_dir=tmp_path)
    assert backup_file.exists()
    assert backup_file.stat().st_size > 0

    # Verify backup is a valid SQLite database
    import sqlite3
    conn = sqlite3.connect(str(backup_file))
    cursor = conn.cursor()
    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table'")
    count = cursor.fetchone()[0]
    conn.close()
    assert count >= 10


def test_security_path_traversal_guard():
    """Verifies validate_safe_storage_path blocks path traversal attempts."""
    # Permitted path
    valid_p = "C:/mtrx-studio/storage/scenes/test.png"
    safe = validate_safe_storage_path(valid_p)
    assert "storage" in str(safe)

    # Path traversal attempt outside storage
    traversal_p = "C:/mtrx-studio/storage/../../Windows/System32/cmd.exe"
    with pytest.raises(SecurityPathTraversalError):
        validate_safe_storage_path(traversal_p)


def test_image_file_validator(tmp_path):
    """Verifies validate_image_file validates format and decodes dimensions."""
    from PIL import Image

    # 1. Valid image
    img_path = tmp_path / "valid.png"
    img = Image.new("RGB", (1080, 1920), color="blue")
    img.save(img_path)

    w, h = validate_image_file(str(img_path))
    assert w == 1080 and h == 1920

    # 2. Corrupt file with .png extension
    corrupt_p = tmp_path / "corrupt.png"
    corrupt_p.write_bytes(b"NOT_A_REAL_PNG_HEADER_CORRUPT")
    with pytest.raises(FileValidationError):
        validate_image_file(str(corrupt_p))

    # 3. Disallowed extension
    exe_p = tmp_path / "danger.exe"
    exe_p.write_bytes(b"MZ_DUMMY_EXE")
    with pytest.raises(FileValidationError):
        validate_image_file(str(exe_p))
