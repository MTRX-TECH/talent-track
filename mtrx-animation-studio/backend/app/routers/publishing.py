"""
MTRX Animation Studio - Publishing, Distribution & Analytics API Router
Exposes FIFO queue dispatch, Manual Publish Pack generation, mark-published transitions,
append-only audit logs, and authentic analytics overview.
"""

from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PublishAuditLog
from app.services.distribution_service import (
    DistributionService, DistributionApprovalError, DistributionSequenceError
)
from app.publishers.manual_pack import ManualPublishPackGenerator
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/api/publish", tags=["Publishing & Distribution"])


class QueueDispatchRequest(BaseModel):
    episode_variant_id: str
    platform: str = Field("manual", description="youtube, instagram, or manual")
    made_for_kids: int = Field(..., description="Explicit choice: 0 (No) or 1 (Yes). Required!")
    cadence_mode: str = Field("standard", description="standard (1-2/day) or turbo (3/day)")
    custom_title: Optional[str] = None
    custom_description: Optional[str] = None
    custom_tags: Optional[str] = None


class MarkPublishedRequest(BaseModel):
    external_id: Optional[str] = None
    permalink: Optional[str] = None


class ManualAnalyticsEntryRequest(BaseModel):
    publishing_job_id: str
    views: Optional[int] = None
    reach: Optional[int] = None
    likes: Optional[int] = None
    comments: Optional[int] = None
    shares: Optional[int] = None
    avg_watch_time: Optional[float] = None
    retention_rate: Optional[float] = None
    source: str = "manual_entry"


class ChannelSnapshotRequest(BaseModel):
    platform: str
    subscribers_or_followers: int
    account_name: str = "default"
    total_lifetime_views: Optional[int] = None
    total_lifetime_posts: Optional[int] = None
    source: str = "manual_entry"


class InterleaveScheduleRequest(BaseModel):
    story_ids: List[str]
    platform: str = "manual"
    cadence_mode: str = "standard"
    made_for_kids: int = 0
    language: str = "ta"


@router.post("/queue")
def dispatch_to_queue(req: QueueDispatchRequest, db: Session = Depends(get_db)):
    """Dispatches an approved episode variant to the publishing queue."""
    svc = DistributionService(db)
    try:
        job = svc.dispatch_to_queue(
            episode_variant_id=req.episode_variant_id,
            platform=req.platform,
            made_for_kids=req.made_for_kids,
            cadence_mode=req.cadence_mode,
            custom_title=req.custom_title,
            custom_description=req.custom_description,
            custom_tags=req.custom_tags,
        )
        return {
            "status": "success",
            "publishing_job_id": job.id,
            "platform": job.platform,
            "queue_status": job.status,
            "scheduled_for": job.scheduled_for.isoformat() if job.scheduled_for else None,
            "made_for_kids": job.made_for_kids,
            "contains_synthetic_media": job.contains_synthetic_media,
        }
    except (DistributionApprovalError, DistributionSequenceError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal dispatch error: {str(e)}")


@router.get("/queue")
def list_publishing_queue(
    platform: Optional[str] = None,
    status: Optional[str] = None,
    language: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Lists publishing queue jobs with rich story and episode metadata."""
    svc = DistributionService(db)
    return svc.list_queue(platform=platform, status=status, language=language)


@router.post("/queue/{queue_id}/manual-pack")
def generate_manual_publish_pack(queue_id: str, db: Session = Depends(get_db)):
    """Generates the Manual Publish Pack ZIP archive with MP4, thumbnail, metadata & CC-BY-4.0 attribution."""
    gen = ManualPublishPackGenerator(db)
    try:
        pack_res = gen.generate_pack(publishing_job_id=queue_id)
        return pack_res
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/queue/{queue_id}/manual-pack/download")
def download_manual_publish_pack(queue_id: str, db: Session = Depends(get_db)):
    """Downloads the generated Manual Publish Pack ZIP archive."""
    from app.models import PublishingQueue
    job = db.query(PublishingQueue).filter(PublishingQueue.id == queue_id).first()
    if not job or not job.permalink:
        raise HTTPException(status_code=404, detail="Publish pack has not been generated for this job yet")

    # Clean file:/// prefix if present
    path_str = job.permalink
    if path_str.startswith("file:///"):
        path_str = path_str[8:]
    p = Path(path_str)
    if not p.exists():
        raise HTTPException(status_code=404, detail=f"ZIP file not found at {path_str}")

    return FileResponse(
        path=str(p),
        filename=p.name,
        media_type="application/zip"
    )


@router.post("/queue/{queue_id}/mark-published")
def mark_published(queue_id: str, req: MarkPublishedRequest, db: Session = Depends(get_db)):
    """Marks a queue job as published and records external links into the audit log."""
    svc = DistributionService(db)
    try:
        job = svc.mark_published(
            publishing_job_id=queue_id,
            external_id=req.external_id,
            permalink=req.permalink,
        )
        return {
            "status": "success",
            "publishing_job_id": job.id,
            "queue_status": job.status,
            "published_at": job.published_at.isoformat() if job.published_at else None,
            "permalink": job.permalink,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/audit-logs")
def list_audit_logs(limit: int = 50, db: Session = Depends(get_db)):
    """Returns the append-only distribution audit trail."""
    logs = (
        db.query(PublishAuditLog)
        .order_by(PublishAuditLog.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": l.id,
            "publishing_job_id": l.publishing_job_id,
            "episode_variant_id": l.episode_variant_id,
            "platform": l.platform,
            "action": l.action,
            "actor": l.actor,
            "timestamp": l.timestamp.isoformat(),
            "details": l.details_json,
        }
        for l in logs
    ]


@router.get("/analytics/overview")
def get_analytics_overview(db: Session = Depends(get_db)):
    """Returns genuine performance analytics with authentic empty states."""
    svc = AnalyticsService(db)
    return svc.get_overview()


@router.post("/analytics/manual-entry")
def record_manual_analytics(req: ManualAnalyticsEntryRequest, db: Session = Depends(get_db)):
    """Records real performance metrics from YouTube Studio / Instagram Insights (manual or CSV entry)."""
    svc = AnalyticsService(db)
    try:
        rec = svc.record_metric(
            publishing_job_id=req.publishing_job_id,
            views=req.views,
            reach=req.reach,
            likes=req.likes,
            comments=req.comments,
            shares=req.shares,
            avg_watch_time=req.avg_watch_time,
            retention_rate=req.retention_rate,
            source=req.source,
        )
        return {
            "status": "success",
            "record_id": rec.id,
            "views": rec.views,
            "likes": rec.likes,
            "source": rec.source,
            "recorded_at": rec.recorded_at.isoformat(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analytics/channel-snapshot")
def record_channel_snapshot(req: ChannelSnapshotRequest, db: Session = Depends(get_db)):
    """Records audience growth (subscriber/follower count) over time."""
    svc = AnalyticsService(db)
    try:
        snap = svc.record_channel_snapshot(
            platform=req.platform,
            subscribers_or_followers=req.subscribers_or_followers,
            account_name=req.account_name,
            total_lifetime_views=req.total_lifetime_views,
            total_lifetime_posts=req.total_lifetime_posts,
            source=req.source,
        )
        return {
            "status": "success",
            "snapshot_id": snap.id,
            "platform": snap.platform,
            "subscribers_or_followers": snap.subscribers_or_followers,
            "recorded_at": snap.recorded_at.isoformat(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/analytics/comparisons")
def get_analytics_comparisons(db: Session = Depends(get_db)):
    """Returns comparative performance breakdown by animation style and language."""
    svc = AnalyticsService(db)
    return svc.get_comparisons()


@router.get("/analytics/channel-snapshots")
def list_channel_snapshots(platform: Optional[str] = None, db: Session = Depends(get_db)):
    """Returns chronological channel growth snapshots."""
    svc = AnalyticsService(db)
    return svc.get_channel_snapshots(platform=platform)


@router.post("/interleave-schedule")
def schedule_interleaved_stories(req: InterleaveScheduleRequest, db: Session = Depends(get_db)):
    """
    Schedules round-robin interleaved batch across active stories:
    Slot 1: Story 1, Slot 2: Story 2, Slot 3: Story 3...
    Skips unapproved stories gracefully.
    """
    svc = DistributionService(db)
    jobs = svc.schedule_batch_interleaved(
        story_ids=req.story_ids,
        platform=req.platform,
        cadence_mode=req.cadence_mode,
        made_for_kids=req.made_for_kids,
        language=req.language,
    )
    return {
        "status": "success",
        "queued_jobs_count": len(jobs),
        "job_ids": [j.id for j in jobs],
    }
