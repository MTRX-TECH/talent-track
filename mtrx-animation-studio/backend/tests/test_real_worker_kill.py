"""
MTRX Animation Studio - Subprocess Hard Kill & Resume Test
Spawns a real OS worker subprocess, kills it mid-job with SIGKILL/terminate,
re-spawns a new worker, and verifies graceful orphan recovery and completion.
"""

import os
import sys
import time
import subprocess
from datetime import datetime, timedelta
import pytest
from app.database import SessionLocal
from app.models.job import Job
from app.worker import StudioWorker

@pytest.fixture
def db():
    session = SessionLocal()
    session.query(Job).delete()
    session.commit()
    yield session
    session.rollback()
    session.close()

def test_real_subprocess_kill_and_resume(db):
    python_exe = sys.executable

    # 1. Enqueue a job
    job = Job(
        job_type="test_render_kill",
        entity_type="render",
        entity_id="render_kill_target",
        payload_json='{"duration": 10}',
        input_hash="hash_kill_test_999",
        status="queued",
        max_retries=3
    )
    db.add(job)
    db.commit()
    job_id = job.id

    # 2. Launch worker as a real OS subprocess
    backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    proc = subprocess.Popen(
        [python_exe, "-m", "app.worker"],
        cwd=backend_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    try:
        # Wait up to 5 seconds for worker to claim the job
        claimed = False
        for _ in range(15):
            time.sleep(0.3)
            db.expire_all()
            j = db.get(Job, job_id)
            if j and j.status == "running":
                claimed = True
                break

        assert claimed, "Worker subprocess did not claim the job within timeout"

        # 3. Hard kill the worker process mid-execution
        proc.kill()
        proc.wait(timeout=3)
        assert proc.poll() is not None, "Worker process failed to terminate"

        # 4. Verify job is currently stranded in 'running' state with the dead worker's lease
        db.expire_all()
        stranded_job = db.get(Job, job_id)
        assert stranded_job.status == "running"
        assert stranded_job.locked_by is not None

        # 5. Simulate expiration of the 60s lease timeout
        stranded_job.heartbeat_at = datetime.utcnow() - timedelta(seconds=70)
        db.commit()

        # 6. Instantiate a new worker and trigger crash recovery
        recovery_worker = StudioWorker()
        recovery_worker.recover_orphaned_jobs()

        # 7. Verify job was safely reset to 'queued' with an incremented attempt count
        db.expire_all()
        recovered_job = db.get(Job, job_id)
        assert recovered_job.status == "queued"
        assert recovered_job.locked_by is None
        assert "Reclaimed after worker timeout" in recovered_job.error_message

        # 8. Let the new worker process and complete the job cleanly
        claimed_again = recovery_worker.claim_next_job()
        assert claimed_again is not None
        assert claimed_again.id == job_id
        recovery_worker.execute_job(claimed_again)

        db.expire_all()
        final_job = db.get(Job, job_id)
        assert final_job.status == "completed"
        assert final_job.progress_pct == 100

    finally:
        if proc.poll() is None:
            proc.kill()
