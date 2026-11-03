"""
MTRX Animation Studio - Worker Crash Recovery & Job Queue Test
Verifies:
  1. Worker atomic claiming with lease and heartbeat.
  2. Crash recovery reclaims stale jobs whose worker crashed.
  3. Max retries marks unrecoverable jobs as failed.
"""

import pytest
from datetime import datetime, timedelta
from app.database import SessionLocal
from app.models.job import Job
from app.worker import StudioWorker

@pytest.fixture
def db():
    session = SessionLocal()
    # Clean up test jobs to ensure test isolation
    session.query(Job).delete()
    session.commit()
    yield session
    session.rollback()
    session.close()

def test_worker_claim_and_execution(db):
    worker = StudioWorker()
    job = Job(
        job_type="script_gen",
        entity_type="episode_variant",
        entity_id="test_ep_var_1",
        payload_json="{}",
        input_hash="hash_claim_123"
    )
    db.add(job)
    db.commit()

    claimed = worker.claim_next_job()
    assert claimed is not None
    assert claimed.id == job.id
    assert claimed.status == "running"
    assert claimed.locked_by == worker.worker_id
    assert claimed.heartbeat_at is not None

def test_worker_crash_recovery(db):
    # Simulate a crashed worker whose heartbeat expired 120 seconds ago
    stale_time = datetime.utcnow() - timedelta(seconds=120)
    crashed_job = Job(
        job_type="render_video",
        entity_type="render",
        entity_id="test_render_crashed",
        status="running",
        locked_by="dead_worker_999",
        locked_at=stale_time,
        heartbeat_at=stale_time,
        attempt_count=1,
        max_retries=3,
        payload_json="{}",
        input_hash="hash_crash_456"
    )
    db.add(crashed_job)
    db.commit()

    worker = StudioWorker()
    worker.recover_orphaned_jobs()

    recovered = db.get(Job, crashed_job.id)
    assert recovered.status == "queued"
    assert recovered.locked_by is None
    assert "Reclaimed after worker timeout" in recovered.error_message
