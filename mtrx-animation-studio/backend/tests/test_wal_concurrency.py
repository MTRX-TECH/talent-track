"""
MTRX Animation Studio - SQLite WAL Concurrent Write Test
Verifies that multiple concurrent processes can read and write without 'database is locked' errors under WAL mode.
"""

import time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from app.database import SessionLocal
from app.models.job import Job

def write_job(worker_num: int, count: int):
    db = SessionLocal()
    for i in range(count):
        job = Job(
            job_type=f"concurrent_test_{worker_num}",
            entity_type="test",
            entity_id=f"e_{worker_num}_{i}",
            payload_json="{}",
            input_hash=f"hash_{worker_num}_{i}_{time.time()}",
            status="queued"
        )
        db.add(job)
        db.commit()
    db.close()
    return count

def test_concurrent_wal_writes():
    workers = 3
    jobs_per_worker = 15

    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(write_job, w, jobs_per_worker) for w in range(workers)]
        results = [f.result() for f in futures]

    assert sum(results) == workers * jobs_per_worker

    db = SessionLocal()
    total = db.query(Job).filter(Job.job_type.like("concurrent_test_%")).count()
    db.close()

    assert total == workers * jobs_per_worker
