"""
MTRX Animation Studio - Distribution & Publishing Queue Service
Implements the FIFO scheduling dispatcher across per-story, per-language, and per-platform queues.
Enforces strict episode ordering, human approval verification, cadence spacing, and append-only audit logs.
"""

import json
import logging
from datetime import datetime, timedelta, time
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import (
    PublishingQueue, EpisodeVariant, VideoRender, Episode, Story,
    PublishMetadata, PublishAuditLog
)

logger = logging.getLogger(__name__)


class DistributionSequenceError(Exception):
    """Raised when an episode is queued out of chronological order."""
    pass


class DistributionApprovalError(Exception):
    """Raised when an unapproved variant or mismatched render hash is queued."""
    pass


class DistributionService:
    def __init__(self, db: Session):
        self.db = db

    def dispatch_to_queue(
        self,
        episode_variant_id: str,
        platform: str,  # 'youtube', 'instagram', or 'manual'
        made_for_kids: int,  # 0 or 1, REQUIRED (no default!)
        cadence_mode: str = "standard",  # 'standard' (1-2/day) or 'turbo' (3/day)
        actor: str = "studio_director",
        scheduled_for: Optional[datetime] = None,
        custom_title: Optional[str] = None,
        custom_description: Optional[str] = None,
        custom_tags: Optional[str] = None,
    ) -> PublishingQueue:
        """
        Dispatches an approved episode variant to the publishing queue.
        Enforces:
          1. Explicit made_for_kids choice (0 or 1).
          2. Variant approval & render hash validation.
          3. Strict chronological episode sequence (Ep N cannot precede Ep N-1).
          4. Platform uniqueness on (video_render_id, platform).
          5. Cadence spacing (standard vs turbo).
          6. Append-only audit logging.
        """
        if made_for_kids not in (0, 1):
            raise ValueError("made_for_kids must be explicitly specified as 0 or 1")

        if platform not in ("youtube", "instagram", "manual"):
            raise ValueError(f"Invalid platform '{platform}'. Must be 'youtube', 'instagram', or 'manual'")

        variant = self.db.query(EpisodeVariant).filter(EpisodeVariant.id == episode_variant_id).first()
        if not variant:
            raise ValueError(f"EpisodeVariant {episode_variant_id} not found")

        # 1. State Validation: Must be approved with valid hash
        if variant.status != "approved":
            raise DistributionApprovalError(
                f"Variant {variant.id} cannot be published: status is '{variant.status}', expected 'approved'."
            )
        if not variant.approval_render_hash:
            raise DistributionApprovalError(
                f"Variant {variant.id} cannot be published: approval_render_hash is missing."
            )

        render = self.db.query(VideoRender).filter(
            VideoRender.episode_variant_id == variant.id,
            VideoRender.asset_hash == variant.approval_render_hash,
            VideoRender.superseded_at == None,
        ).first()

        if not render:
            raise DistributionApprovalError(
                f"No active VideoRender matches variant approval hash '{variant.approval_render_hash}'."
            )

        episode = self.db.query(Episode).filter(Episode.id == variant.episode_id).first()
        story = self.db.query(Story).filter(Story.id == episode.story_id).first()

        # 2. Strict Episode Sequence Order Check
        # For episode N > 1, episode N-1 must already be published or queued ahead
        if episode.episode_number > 1:
            prev_ep = self.db.query(Episode).filter(
                Episode.story_id == story.id,
                Episode.episode_number == episode.episode_number - 1
            ).first()

            if prev_ep:
                prev_var = self.db.query(EpisodeVariant).filter(
                    EpisodeVariant.episode_id == prev_ep.id,
                    EpisodeVariant.language == variant.language
                ).first()

                if not prev_var:
                    raise DistributionSequenceError(
                        f"Cannot queue Episode {episode.episode_number}: Episode {prev_ep.episode_number} "
                        f"({variant.language}) variant does not exist."
                    )

                prev_job = self.db.query(PublishingQueue).filter(
                    PublishingQueue.episode_variant_id == prev_var.id,
                    PublishingQueue.platform == platform
                ).first()

                if not prev_job or prev_job.status not in ("queued", "publishing", "published", "needs_manual"):
                    raise DistributionSequenceError(
                        f"Strict Sequence Violation: Episode {episode.episode_number} cannot be queued before "
                        f"Episode {prev_ep.episode_number} is scheduled or published on {platform}."
                    )

        # 3. Check for existing queue entry on (video_render_id, platform)
        existing_job = self.db.query(PublishingQueue).filter(
            PublishingQueue.video_render_id == render.id,
            PublishingQueue.platform == platform
        ).first()
        if existing_job:
            return existing_job

        # 4. Calculate Scheduled Slot (Cadence: 1-2/day standard, 3/day turbo)
        if not scheduled_for:
            scheduled_for = self._calculate_next_slot(story.id, platform, cadence_mode)

        # 5. Ensure PublishMetadata exists
        meta = self.db.query(PublishMetadata).filter(
            PublishMetadata.episode_variant_id == variant.id,
            PublishMetadata.platform == platform
        ).first()

        lang_label = "Tamil" if variant.language == "ta" else "English"
        default_title = f"{story.title} - Episode {episode.episode_number} ({lang_label})"
        default_desc = f"{episode.summary or story.description}\n\nVoice: Piper TTS (Rasa dataset, AI4Bharat, CC-BY-4.0)"
        tags_str = f"#MTRX #Animation #{story.genre.replace(' ', '')} #{lang_label}"

        if not meta:
            meta = PublishMetadata(
                episode_variant_id=variant.id,
                platform=platform,
                title=custom_title or default_title,
                description=custom_description or default_desc,
                tags=custom_tags or tags_str,
                language=variant.language,
                privacy_status="private",
                scheduled_time=scheduled_for
            )
            self.db.add(meta)
        else:
            if custom_title:
                meta.title = custom_title
            if custom_description:
                meta.description = custom_description
            if custom_tags:
                meta.tags = custom_tags
            meta.scheduled_time = scheduled_for

        # 6. Create PublishingQueue job
        queue_job = PublishingQueue(
            episode_variant_id=variant.id,
            video_render_id=render.id,
            platform=platform,
            status="queued",
            scheduled_for=scheduled_for,
            made_for_kids=made_for_kids,
            contains_synthetic_media=True,
        )
        self.db.add(queue_job)
        self.db.commit()
        self.db.refresh(queue_job)

        # 7. Write to Append-Only PublishAuditLog
        audit = PublishAuditLog(
            publishing_job_id=queue_job.id,
            episode_variant_id=variant.id,
            platform=platform,
            action="scheduled",
            actor=actor,
            details_json=json.dumps({
                "story_id": story.id,
                "episode_number": episode.episode_number,
                "scheduled_for": scheduled_for.isoformat(),
                "cadence_mode": cadence_mode,
                "render_hash": render.asset_hash,
                "made_for_kids": made_for_kids,
            })
        )
        self.db.add(audit)
        self.db.commit()

        return queue_job

    def _calculate_next_slot(self, story_id: str, platform: str, cadence_mode: str) -> datetime:
        """Calculates next publish slot based on 1-2/day standard or 3/day turbo."""
        now = datetime.utcnow()
        # Find latest scheduled time for any job on this platform
        latest_job = self.db.query(PublishingQueue).filter(
            PublishingQueue.platform == platform,
            PublishingQueue.scheduled_for != None
        ).order_by(PublishingQueue.scheduled_for.desc()).first()

        base_time = latest_job.scheduled_for if latest_job and latest_job.scheduled_for > now else now

        if cadence_mode == "turbo":
            # 3 per day: ~8 hour spacing (08:00, 14:00, 20:00)
            return base_time + timedelta(hours=8)
        else:
            # 1-2 per day standard: ~12 hour spacing (09:00, 18:00)
            return base_time + timedelta(hours=12)

    def mark_published(
        self,
        publishing_job_id: str,
        external_id: Optional[str] = None,
        permalink: Optional[str] = None,
        actor: str = "studio_director"
    ) -> PublishingQueue:
        """Marks a queue job as published and logs to audit trail."""
        job = self.db.query(PublishingQueue).filter(PublishingQueue.id == publishing_job_id).first()
        if not job:
            raise ValueError(f"PublishingQueue job {publishing_job_id} not found")

        job.status = "published"
        job.published_at = datetime.utcnow()
        if external_id:
            job.external_id = external_id
        if permalink:
            job.permalink = permalink

        self.db.commit()
        self.db.refresh(job)

        audit = PublishAuditLog(
            publishing_job_id=job.id,
            episode_variant_id=job.episode_variant_id,
            platform=job.platform,
            action="published",
            actor=actor,
            details_json=json.dumps({
                "external_id": external_id,
                "permalink": permalink,
                "published_at": job.published_at.isoformat(),
            })
        )
        self.db.add(audit)
        self.db.commit()

        return job

    def list_queue(
        self,
        platform: Optional[str] = None,
        status: Optional[str] = None,
        language: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Lists publishing queue jobs with rich joins on episode, story, and render."""
        query = self.db.query(
            PublishingQueue, EpisodeVariant, Episode, Story, VideoRender
        ).join(
            EpisodeVariant, PublishingQueue.episode_variant_id == EpisodeVariant.id
        ).join(
            Episode, EpisodeVariant.episode_id == Episode.id
        ).join(
            Story, Episode.story_id == Story.id
        ).join(
            VideoRender, PublishingQueue.video_render_id == VideoRender.id
        )

        if platform:
            query = query.filter(PublishingQueue.platform == platform)
        if status:
            query = query.filter(PublishingQueue.status == status)
        if language:
            query = query.filter(EpisodeVariant.language == language)

        results = query.order_by(PublishingQueue.scheduled_for.asc()).all()

        queue_list = []
        for q, var, ep, st, rnd in results:
            queue_list.append({
                "id": q.id,
                "story_id": st.id,
                "story_title": st.title,
                "episode_number": ep.episode_number,
                "episode_title": ep.title,
                "language": var.language,
                "platform": q.platform,
                "status": q.status,
                "scheduled_for": q.scheduled_for.isoformat() if q.scheduled_for else None,
                "published_at": q.published_at.isoformat() if q.published_at else None,
                "external_id": q.external_id,
                "permalink": q.permalink,
                "made_for_kids": q.made_for_kids,
                "contains_synthetic_media": q.contains_synthetic_media,
                "video_render_id": rnd.id,
                "duration_seconds": rnd.duration_seconds,
                "render_hash": rnd.asset_hash,
                "created_at": q.created_at.isoformat(),
            })
        return queue_list
