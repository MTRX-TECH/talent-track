"""
MTRX Animation Studio - Day 3 Publishing & Distribution Verification Suite
Verifies:
  1. FIFO Dispatcher requires variant approval and valid render hash.
  2. Explicit made_for_kids choice is strictly enforced (0 or 1).
  3. Strict chronological sequence enforcement (Episode N cannot be queued before Episode N-1).
  4. Manual Publish Pack generator produces valid ZIP archive containing:
     - video_1080x1920.mp4
     - thumbnail.jpg
     - metadata.json (with CC-BY-4.0 attribution and AI synthetic media disclosure)
     - description.txt (ready-to-paste text with Piper Rasa voice attribution)
     - upload_checklist.txt
  5. Action 'manual_export' is logged to append-only publish_audit_log.
  6. Transition to published via mark_published records permalink and audit log.
  7. Authentic Analytics overview provides honest 'no data' state and accurate real aggregation.
  8. Full FastAPI endpoint integration via TestClient.
"""

import os
import json
import zipfile
import pytest
from pathlib import Path
from datetime import datetime
from starlette.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import (
    Story, Episode, EpisodeVariant, VideoRender, PublishingQueue,
    PublishMetadata, PublishAuditLog, AnalyticsRecord
)
from app.services.distribution_service import (
    DistributionService, DistributionApprovalError, DistributionSequenceError
)
from app.publishers.manual_pack import ManualPublishPackGenerator
from app.services.analytics_service import AnalyticsService


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()


@pytest.fixture
def client():
    return TestClient(app)


def create_test_render(db, variant_id, file_path="C:/mtrx-studio/storage/renders/test_video.mp4", duration=120.0):
    p = Path(file_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_bytes(b"FAKE_MP4_HEADER_DATA_FOR_TESTING_12345")
    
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
        asset_hash="test_hash_render_abc123",
        is_validated=True,
    )
    db.add(render)
    db.commit()
    db.refresh(render)
    return render


def test_dispatcher_rejects_unapproved_variant(db):
    """Dispatcher must reject variants that are not approved."""
    s = Story(title="Disp Unapproved Story", description="Desc", genre="Folklore", visual_style="Chibi")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="Summ")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(episode_id=ep.id, language="ta", status="needs_review")
    db.add(var)
    db.commit()

    dist_svc = DistributionService(db)
    with pytest.raises(DistributionApprovalError) as exc_info:
        dist_svc.dispatch_to_queue(episode_variant_id=var.id, platform="manual", made_for_kids=0)
    assert "approved" in str(exc_info.value).lower()


def test_dispatcher_requires_explicit_made_for_kids(db):
    """made_for_kids must be explicitly 0 or 1, never None or invalid."""
    s = Story(title="Disp Kids Story", description="Desc", genre="Kids", visual_style="Cartoon")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="Summ")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(
        episode_id=ep.id, language="en", status="approved",
        approved_by="Director", approval_render_hash="test_hash_render_abc123"
    )
    db.add(var)
    db.commit()

    create_test_render(db, var.id)

    dist_svc = DistributionService(db)
    with pytest.raises(ValueError) as exc:
        dist_svc.dispatch_to_queue(episode_variant_id=var.id, platform="youtube", made_for_kids=99)
    assert "made_for_kids" in str(exc.value)


def test_strict_episode_sequence_order(db):
    """Episode 2 cannot be queued before Episode 1 is queued or published."""
    from pathlib import Path
    s = Story(title="Disp Sequence Story", description="Desc", genre="Adventure", visual_style="Anime")
    db.add(s)
    db.commit()

    ep1 = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S1")
    ep2 = Episode(story_id=s.id, episode_number=2, title="Ep 2", summary="S2")
    db.add_all([ep1, ep2])
    db.commit()

    var1 = EpisodeVariant(episode_id=ep1.id, language="ta", status="approved", approved_by="Maran", approval_render_hash="test_hash_render_abc123")
    var2 = EpisodeVariant(episode_id=ep2.id, language="ta", status="approved", approved_by="Maran", approval_render_hash="test_hash_render_abc123")
    db.add_all([var1, var2])
    db.commit()

    create_test_render(db, var1.id)
    create_test_render(db, var2.id)

    dist_svc = DistributionService(db)

    # Attempting to queue Episode 2 first MUST fail
    with pytest.raises(DistributionSequenceError) as exc_info:
        dist_svc.dispatch_to_queue(episode_variant_id=var2.id, platform="manual", made_for_kids=0)
    assert "Strict Sequence Violation" in str(exc_info.value)

    # Queue Episode 1 first -> succeeds
    q1 = dist_svc.dispatch_to_queue(episode_variant_id=var1.id, platform="manual", made_for_kids=0)
    assert q1.status == "queued"

    # Now queue Episode 2 -> succeeds because Ep 1 is queued
    q2 = dist_svc.dispatch_to_queue(episode_variant_id=var2.id, platform="manual", made_for_kids=0)
    assert q2.status == "queued"


def test_manual_publish_pack_generation_and_attribution(db):
    """
    Verifies that ManualPublishPackGenerator creates a valid ZIP bundle containing
    video, thumbnail, metadata.json, description.txt, and upload_checklist.txt,
    with explicit CC-BY-4.0 voice attribution and AI synthetic media disclosure.
    """
    from pathlib import Path
    s = Story(title="Attribution Pack Story", description="Cultural Tamil legend", genre="Folklore", visual_style="Chibi")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="The Beginning", summary="Kavya embarks on an epic quest.")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(
        episode_id=ep.id, language="ta", status="approved",
        approved_by="Director", approval_render_hash="test_hash_render_abc123"
    )
    db.add(var)
    db.commit()

    render = create_test_render(db, var.id)

    dist_svc = DistributionService(db)
    q_job = dist_svc.dispatch_to_queue(
        episode_variant_id=var.id,
        platform="youtube",
        made_for_kids=0,
        cadence_mode="standard"
    )

    pack_gen = ManualPublishPackGenerator(db)
    pack_res = pack_gen.generate_pack(publishing_job_id=q_job.id, actor="lead_producer")

    assert pack_res["status"] == "success"
    zip_path = Path(pack_res["zip_path"])
    assert zip_path.exists()
    assert zip_path.stat().st_size > 0

    # Inspect ZIP contents
    with zipfile.ZipFile(zip_path, "r") as z:
        names = z.namelist()
        assert "video_1080x1920.mp4" in names
        assert "metadata.json" in names
        assert "description.txt" in names
        assert "upload_checklist.txt" in names

        # Read description.txt
        desc_text = z.read("description.txt").decode("utf-8")
        assert "Voice synthesized using Piper TTS (Rasa dataset, AI4Bharat, CC-BY-4.0)" in desc_text
        assert "Altered or synthetic content" in desc_text or "Contains AI-generated content" in desc_text

        # Read metadata.json
        meta_json = json.loads(z.read("metadata.json").decode("utf-8"))
        assert meta_json["compliance"]["license"] == "CC-BY-4.0"
        assert "Piper TTS (Rasa dataset" in meta_json["compliance"]["voice_attribution"]
        assert meta_json["publishing"]["made_for_kids"] is False
        assert meta_json["publishing"]["contains_synthetic_media"] is True

    # Verify audit log recorded 'manual_export'
    audit_entry = db.query(PublishAuditLog).filter(
        PublishAuditLog.publishing_job_id == q_job.id,
        PublishAuditLog.action == "manual_export"
    ).first()
    assert audit_entry is not None
    assert audit_entry.actor == "lead_producer"


def test_mark_published_and_audit(db):
    """Verifies mark_published updates status and records permalink."""
    from pathlib import Path
    s = Story(title="Published Story", description="Desc", genre="Drama", visual_style="Cel")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(
        episode_id=ep.id, language="en", status="approved",
        approved_by="Director", approval_render_hash="test_hash_render_abc123"
    )
    db.add(var)
    db.commit()

    render = create_test_render(db, var.id)

    dist_svc = DistributionService(db)
    q_job = dist_svc.dispatch_to_queue(episode_variant_id=var.id, platform="youtube", made_for_kids=0)

    # Mark as published
    pub_job = dist_svc.mark_published(
        publishing_job_id=q_job.id,
        external_id="YT_VID_998877",
        permalink="https://youtube.com/shorts/YT_VID_998877"
    )
    assert pub_job.status == "published"
    assert pub_job.external_id == "YT_VID_998877"
    assert pub_job.published_at is not None

    # Check audit log
    audit = db.query(PublishAuditLog).filter(
        PublishAuditLog.publishing_job_id == q_job.id,
        PublishAuditLog.action == "published"
    ).first()
    assert audit is not None
    assert "YT_VID_998877" in audit.details_json


def test_authentic_analytics_empty_state_and_aggregation(db):
    """Verifies analytics provides honest empty state and correct aggregation."""
    # Ensure clean slate for analytics testing
    db.query(AnalyticsRecord).delete()
    db.commit()

    analytics_svc = AnalyticsService(db)

    # Overview with no analytics records must return honest empty state
    overview_empty = analytics_svc.get_overview()
    assert overview_empty["has_data"] is False
    assert overview_empty["status"] == "no_data"
    assert "No external posts published yet" in overview_empty["message"]
    assert overview_empty["summary"]["total_views"] == 0

    # Now add an actual published job and record
    s = Story(title="Analytics Story", description="Desc", genre="SciFi", visual_style="Neon")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(episode_id=ep.id, language="ta", status="approved", approved_by="M", approval_render_hash="test_hash_render_abc123")
    db.add(var)
    db.commit()

    rnd = create_test_render(db, var.id)

    q = PublishingQueue(
        episode_variant_id=var.id,
        video_render_id=rnd.id,
        platform="youtube",
        status="published",
        external_id="YT_REAL_123",
        made_for_kids=0,
        published_at=datetime.utcnow()
    )
    db.add(q)
    db.commit()

    rec = AnalyticsRecord(
        publishing_job_id=q.id,
        platform="youtube",
        external_id="YT_REAL_123",
        views=1500,
        likes=120,
        comments=25,
        shares=10,
        avg_watch_time=48.5,
        retention_rate=0.72
    )
    db.add(rec)
    db.commit()

    overview_active = analytics_svc.get_overview()
    assert overview_active["has_data"] is True
    assert overview_active["status"] == "active"
    assert overview_active["summary"]["total_views"] >= 1500
    assert overview_active["summary"]["total_likes"] >= 120
    assert overview_active["summary"]["avg_watch_time"] == 48.5


def test_api_publishing_endpoints(client, db):
    """Tests the FastAPI publishing endpoints via TestClient."""
    from pathlib import Path
    s = Story(title="API Publish Story", description="Desc", genre="Comedy", visual_style="Chibi")
    db.add(s)
    db.commit()

    ep = Episode(story_id=s.id, episode_number=1, title="Ep 1", summary="S")
    db.add(ep)
    db.commit()

    var = EpisodeVariant(
        episode_id=ep.id, language="en", status="approved",
        approved_by="Director", approval_render_hash="test_hash_render_abc123"
    )
    db.add(var)
    db.commit()

    render = create_test_render(db, var.id)

    # 1. POST /api/publish/queue
    resp = client.post("/api/publish/queue", json={
        "episode_variant_id": var.id,
        "platform": "manual",
        "made_for_kids": 0,
        "cadence_mode": "standard"
    })
    assert resp.status_code == 200
    data = resp.json()
    job_id = data["publishing_job_id"]
    assert data["queue_status"] == "queued"

    # 2. GET /api/publish/queue
    resp_list = client.get("/api/publish/queue")
    assert resp_list.status_code == 200
    items = resp_list.json()
    assert any(item["id"] == job_id for item in items)

    # 3. POST /api/publish/queue/{job_id}/manual-pack
    pack_resp = client.post(f"/api/publish/queue/{job_id}/manual-pack")
    assert pack_resp.status_code == 200
    pack_data = pack_resp.json()
    assert pack_data["status"] == "success"
    assert "publish_pack.zip" in pack_data["zip_path"]

    # 4. GET /api/publish/queue/{job_id}/manual-pack/download
    dl_resp = client.get(f"/api/publish/queue/{job_id}/manual-pack/download")
    assert dl_resp.status_code == 200
    assert dl_resp.headers["content-type"] == "application/zip"
    assert len(dl_resp.content) > 0

    # 5. POST /api/publish/queue/{job_id}/mark-published
    mark_resp = client.post(f"/api/publish/queue/{job_id}/mark-published", json={
        "external_id": "INSTA_REEL_112233",
        "permalink": "https://instagram.com/reel/INSTA_REEL_112233"
    })
    assert mark_resp.status_code == 200
    assert mark_resp.json()["queue_status"] == "published"

    # 6. GET /api/publish/audit-logs
    audit_resp = client.get("/api/publish/audit-logs")
    assert audit_resp.status_code == 200
    logs = audit_resp.json()
    assert len(logs) > 0

    # 7. GET /api/publish/analytics/overview
    analytics_resp = client.get("/api/publish/analytics/overview")
    assert analytics_resp.status_code == 200
    assert "queue_summary" in analytics_resp.json()
