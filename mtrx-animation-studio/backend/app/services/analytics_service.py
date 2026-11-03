"""
MTRX Animation Studio - Authentic Analytics Service
Gathers platform metrics directly from analytics_records, publishing_queue, and channel_snapshots.
Never simulates or fabricates vanity statistics; supports honest manual entry/CSV import,
channel subscriber tracking, and comparative breakdowns by style and language.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import (
    PublishingQueue, AnalyticsRecord, ChannelSnapshot, EpisodeVariant, Episode, Story, VideoRender
)


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def record_metric(
        self,
        publishing_job_id: str,
        views: Optional[int] = None,
        reach: Optional[int] = None,
        likes: Optional[int] = None,
        comments: Optional[int] = None,
        shares: Optional[int] = None,
        avg_watch_time: Optional[float] = None,
        retention_rate: Optional[float] = None,
        source: str = "manual_entry",
    ) -> AnalyticsRecord:
        """Records genuine performance metrics for a publishing job (manual or CSV import)."""
        job = self.db.query(PublishingQueue).filter(PublishingQueue.id == publishing_job_id).first()
        if not job:
            raise ValueError(f"PublishingQueue {publishing_job_id} not found")

        # Validate non-negative numbers
        for val, name in [(views, "views"), (reach, "reach"), (likes, "likes"), (comments, "comments"), (shares, "shares")]:
            if val is not None and val < 0:
                raise ValueError(f"{name} cannot be negative")

        rec = AnalyticsRecord(
            publishing_job_id=job.id,
            platform=job.platform,
            external_id=job.external_id or "manual_post",
            views=views,
            reach=reach,
            likes=likes,
            comments=comments,
            shares=shares,
            avg_watch_time=avg_watch_time,
            retention_rate=retention_rate,
            source=source,
            recorded_at=datetime.utcnow()
        )
        self.db.add(rec)
        self.db.commit()
        self.db.refresh(rec)
        return rec

    def record_channel_snapshot(
        self,
        platform: str,
        subscribers_or_followers: int,
        account_name: str = "default",
        total_lifetime_views: Optional[int] = None,
        total_lifetime_posts: Optional[int] = None,
        source: str = "manual_entry",
    ) -> ChannelSnapshot:
        """Records audience growth snapshot (subscribers / followers) for channel tracking."""
        if subscribers_or_followers < 0:
            raise ValueError("subscribers_or_followers cannot be negative")

        snap = ChannelSnapshot(
            platform=platform,
            account_name=account_name,
            subscribers_or_followers=subscribers_or_followers,
            total_lifetime_views=total_lifetime_views,
            total_lifetime_posts=total_lifetime_posts,
            source=source,
            recorded_at=datetime.utcnow()
        )
        self.db.add(snap)
        self.db.commit()
        self.db.refresh(snap)
        return snap

    def get_overview(self) -> Dict[str, Any]:
        """
        Returns a genuine performance overview.
        If no external posts have been published yet, returns an authentic empty state.
        """
        status_counts = dict(
            self.db.query(PublishingQueue.status, func.count(PublishingQueue.id))
            .group_by(PublishingQueue.status)
            .all()
        )
        queued_count = status_counts.get("queued", 0)
        needs_manual_count = status_counts.get("needs_manual", 0)
        published_count = status_counts.get("published", 0)
        held_count = status_counts.get("held", 0)
        total_queue_jobs = sum(status_counts.values())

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
                    "held_count": held_count,
                },
                "per_platform": {
                    "youtube": {"published": 0, "views": 0, "likes": 0},
                    "instagram": {"published": 0, "views": 0, "likes": 0},
                    "manual": {"exported": needs_manual_count, "published": published_count},
                },
                "recent_posts": [],
            }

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
                "held_count": held_count,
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
                    "source": r.source,
                    "recorded_at": r.recorded_at.isoformat(),
                }
                for r in records[-10:]
            ],
        }

    def get_comparisons(self) -> Dict[str, Any]:
        """Returns performance breakdown by animation style and language."""
        results = (
            self.db.query(
                Story.visual_style,
                EpisodeVariant.language,
                func.count(AnalyticsRecord.id).label("records_count"),
                func.sum(AnalyticsRecord.views).label("total_views"),
                func.sum(AnalyticsRecord.likes).label("total_likes")
            )
            .join(PublishingQueue, AnalyticsRecord.publishing_job_id == PublishingQueue.id)
            .join(EpisodeVariant, PublishingQueue.episode_variant_id == EpisodeVariant.id)
            .join(Episode, EpisodeVariant.episode_id == Episode.id)
            .join(Story, Episode.story_id == Story.id)
            .group_by(Story.visual_style, EpisodeVariant.language)
            .all()
        )

        by_style: Dict[str, Any] = {}
        by_language: Dict[str, Any] = {"ta": {"views": 0, "likes": 0}, "en": {"views": 0, "likes": 0}}

        for style, lang, count, views, likes in results:
            v = views or 0
            l = likes or 0
            if style not in by_style:
                by_style[style] = {"views": 0, "likes": 0, "posts": 0}
            by_style[style]["views"] += v
            by_style[style]["likes"] += l
            by_style[style]["posts"] += count

            if lang in by_language:
                by_language[lang]["views"] += v
                by_language[lang]["likes"] += l

        return {
            "by_style": by_style,
            "by_language": by_language,
        }

    def get_channel_snapshots(self, platform: Optional[str] = None) -> List[Dict[str, Any]]:
        """Returns chronological audience growth snapshots."""
        query = self.db.query(ChannelSnapshot)
        if platform:
            query = query.filter(ChannelSnapshot.platform == platform)
        snaps = query.order_by(ChannelSnapshot.recorded_at.asc()).all()

        return [
            {
                "id": s.id,
                "platform": s.platform,
                "account_name": s.account_name,
                "subscribers_or_followers": s.subscribers_or_followers,
                "total_lifetime_views": s.total_lifetime_views,
                "total_lifetime_posts": s.total_lifetime_posts,
                "source": s.source,
                "recorded_at": s.recorded_at.isoformat(),
            }
            for s in snaps
        ]
