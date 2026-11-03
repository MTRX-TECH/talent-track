"""
MTRX Animation Studio - Authentic Analytics Service
Gathers platform metrics directly from analytics_records and publishing_queue.
Never simulates or fabricates vanity statistics; explicitly provides honest "no data" states.
"""

from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import (
    PublishingQueue, AnalyticsRecord, EpisodeVariant, Episode, Story
)


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def get_overview(self) -> Dict[str, Any]:
        """
        Returns a genuine performance overview.
        If no external posts have been published yet, returns an authentic empty state.
        """
        # Count queue statuses
        status_counts = dict(
            self.db.query(PublishingQueue.status, func.count(PublishingQueue.id))
            .group_by(PublishingQueue.status)
            .all()
        )
        queued_count = status_counts.get("queued", 0)
        needs_manual_count = status_counts.get("needs_manual", 0)
        published_count = status_counts.get("published", 0)
        total_queue_jobs = sum(status_counts.values())

        # Check for actual analytics records
        records = self.db.query(AnalyticsRecord).all()

        if not records or published_count == 0:
            return {
                "has_data": False,
                "status": "no_data",
                "message": "No external posts published yet. Connect YouTube/Instagram accounts or export Manual Publish Packs.",
                "summary": {
                    "total_views": 0,
                    "total_likes": 0,
                    "total_comments": 0,
                    "total_shares": 0,
                    "avg_watch_time": 0.0,
                    "avg_retention_rate": 0.0,
                },
                "queue_summary": {
                    "total_jobs": total_queue_jobs,
                    "queued_count": queued_count,
                    "needs_manual_count": needs_manual_count,
                    "published_count": published_count,
                },
                "per_platform": {
                    "youtube": {"published": 0, "views": 0, "likes": 0},
                    "instagram": {"published": 0, "views": 0, "likes": 0},
                    "manual": {"exported": needs_manual_count, "published": published_count},
                },
                "recent_posts": [],
            }

        # Calculate actual non-negative metrics
        total_views = sum(r.views or 0 for r in records)
        total_likes = sum(r.likes or 0 for r in records)
        total_comments = sum(r.comments or 0 for r in records)
        total_shares = sum(r.shares or 0 for r in records)

        watch_times = [r.avg_watch_time for r in records if r.avg_watch_time is not None]
        avg_watch_time = sum(watch_times) / len(watch_times) if watch_times else 0.0

        retention_rates = [r.retention_rate for r in records if r.retention_rate is not None]
        avg_retention = sum(retention_rates) / len(retention_rates) if retention_rates else 0.0

        return {
            "has_data": True,
            "status": "active",
            "message": f"Metrics aggregated across {len(records)} record(s).",
            "summary": {
                "total_views": total_views,
                "total_likes": total_likes,
                "total_comments": total_comments,
                "total_shares": total_shares,
                "avg_watch_time": round(avg_watch_time, 2),
                "avg_retention_rate": round(avg_retention, 2),
            },
            "queue_summary": {
                "total_jobs": total_queue_jobs,
                "queued_count": queued_count,
                "needs_manual_count": needs_manual_count,
                "published_count": published_count,
            },
            "per_platform": {
                "youtube": {
                    "published": sum(1 for r in records if r.platform == "youtube"),
                    "views": sum(r.views or 0 for r in records if r.platform == "youtube"),
                    "likes": sum(r.likes or 0 for r in records if r.platform == "youtube"),
                },
                "instagram": {
                    "published": sum(1 for r in records if r.platform == "instagram"),
                    "views": sum(r.views or 0 for r in records if r.platform == "instagram"),
                    "likes": sum(r.likes or 0 for r in records if r.platform == "instagram"),
                },
                "manual": {
                    "exported": needs_manual_count,
                    "published": published_count,
                },
            },
            "recent_posts": [
                {
                    "job_id": r.publishing_job_id,
                    "platform": r.platform,
                    "external_id": r.external_id,
                    "views": r.views,
                    "likes": r.likes,
                    "recorded_at": r.recorded_at.isoformat(),
                }
                for r in records[-10:]
            ],
        }
