"""
MTRX Animation Studio - Distribution & Publishing Queue Service
Implements the FIFO scheduling dispatcher across per-story, per-language, and per-platform queues.
Enforces publish-time ordering, upstream failure holding, story interleaving,
metadata character length limits, and append-only audit logging.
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

# Configurable IST posting slots (IST = UTC + 5:30)
# 09:00 IST = 03:30 UTC, 18:00 IST = 12:30 UTC, 21:00 IST = 15:30 UTC
DEFAULT_POSTING_SLOTS_IST = [time(9, 0), time(18, 0)]
TURBO_POSTING_SLOTS_IST = [time(9, 0), time(14, 0), time(19, 0)]


class DistributionSequenceError(Exception):
    """Raised when an episode is queued or published out of chronological order."""
    pass


class DistributionApprovalError(Exception):
    """Raised when an unapproved variant or mismatched render hash is queued."""
    pass


def validate_platform_metadata(
    platform: str,
    title: str,
    description: str,
    tags: Optional[str] = None,
    caption: Optional[str] = None,
):
    """
    Validates platform-specific text limits:
    - YouTube Shorts: Title <= 100 chars, Description <= 5000 chars, Tags <= 500 chars.
    - Instagram Reels: Caption <= 2200 chars, Hashtags <= 30 tags.
    """
    if platform == "youtube":
        if len(title) > 100:
            raise ValueError(f"YouTube title exceeds 100 characters limit (current: {len(title)})")
        if len(description) > 5000:
            raise ValueError(f"YouTube description exceeds 5000 characters limit (current: {len(description)})")
        if tags and len(tags) > 500:
            raise ValueError(f"YouTube tags exceed 500 characters limit (current: {len(tags)})")

    elif platform == "instagram":
        full_caption = caption or f"{title}\n\n{description}"
        if len(full_caption) > 2200:
            raise ValueError(f"Instagram caption exceeds 2200 characters limit (current: {len(full_caption)})")
        hashtags = [w for w in full_caption.split() if w.startswith("#")]
        if len(hashtags) > 30:
            raise ValueError(f"Instagram caption contains {len(hashtags)} hashtags, exceeding 30 hashtags limit")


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
          4. Platform metadata length limits.
          5. Platform uniqueness on (video_render_id, platform).
          6. Cadence spacing (standard vs turbo).
          7. Append-only audit logging.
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

        # 2. Strict Episode Sequence Order Check at schedule time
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

        # 4. Calculate Scheduled Slot
        if not scheduled_for:
            scheduled_for = self._calculate_next_slot(story.id, platform, cadence_mode)

        # 5. Build and validate PublishMetadata
        lang_label = "Tamil" if variant.language == "ta" else "English"
        default_title = f"{story.title} - Episode {episode.episode_number} ({lang_label})"
        default_desc = f"{episode.summary or story.description}\n\nVoice: Piper TTS (Rasa dataset, AI4Bharat, CC-BY-4.0)"
        tags_str = f"#MTRX #Animation #{story.genre.replace(' ', '')} #{lang_label}"

        title = custom_title or default_title
        description = custom_description or default_desc
        tags = custom_tags or tags_str

        validate_platform_metadata(platform, title, description, tags)

        meta = self.db.query(PublishMetadata).filter(
            PublishMetadata.episode_variant_id == variant.id,
            PublishMetadata.platform == platform
        ).first()

        if not meta:
            meta = PublishMetadata(
                episode_variant_id=variant.id,
                platform=platform,
                title=title,
                description=description,
                tags=tags,
                language=variant.language,
                privacy_status="private",
                scheduled_time=scheduled_for
            )
            self.db.add(meta)
        else:
            meta.title = title
            meta.description = description
            meta.tags = tags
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

    def verify_publish_prerequisites(self, publishing_job_id: str) -> None:
        """
        Enforces publish-time ordering:
        Episode N CANNOT publish until Episode N-1 of the same story and language is 'published'.
        If Episode N-1 has failed (publish_failed) or is held (needs_manual/held),
        places Episode N on status='held' with hold_reason and raises DistributionSequenceError.
        """
        job = self.db.query(PublishingQueue).filter(PublishingQueue.id == publishing_job_id).first()
        if not job:
            raise ValueError(f"PublishingQueue job {publishing_job_id} not found")

        variant = self.db.query(EpisodeVariant).filter(EpisodeVariant.id == job.episode_variant_id).first()
        episode = self.db.query(Episode).filter(Episode.id == variant.episode_id).first()
        story = self.db.query(Story).filter(Story.id == episode.story_id).first()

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

                if prev_var:
                    prev_job = self.db.query(PublishingQueue).filter(
                        PublishingQueue.episode_variant_id == prev_var.id,
                        PublishingQueue.platform == job.platform
                    ).first()

                    if not prev_job or prev_job.status != "published":
                        upstream_status = prev_job.status if prev_job else "not_queued"
                        job.status = "held"
                        job.hold_reason = f"Upstream hold: Episode {prev_ep.episode_number} status is '{upstream_status}' (must be 'published')"
                        self.db.commit()

                        audit = PublishAuditLog(
                            publishing_job_id=job.id,
                            episode_variant_id=variant.id,
                            platform=job.platform,
                            action="job_held",
                            actor="system_guard",
                            details_json=json.dumps({
                                "reason": job.hold_reason,
                                "upstream_episode": prev_ep.episode_number,
                                "upstream_status": upstream_status
                            })
                        )
                        self.db.add(audit)
                        self.db.commit()

                        raise DistributionSequenceError(
                            f"Publish-time Ordering Violation: Episode {episode.episode_number} cannot be published "
                            f"because Episode {prev_ep.episode_number} is '{upstream_status}' (must be 'published'). "
                            f"Job {job.id} has been placed on HOLD."
                        )

    def mark_published(
        self,
        publishing_job_id: str,
        external_id: Optional[str] = None,
        permalink: Optional[str] = None,
        actor: str = "studio_director"
    ) -> PublishingQueue:
        """
        Marks a queue job as published, enforcing:
        1. Non-empty live URL or external ID.
        2. Publish-time ordering check (Episode N-1 must be published).
        3. Append-only audit logging.
        """
        clean_url = (permalink or "").strip()
        clean_id = (external_id or "").strip()
        if not clean_url and not clean_id:
            raise ValueError("Mark Live requires pasting the live public URL or video ID (cannot be blank)")

        # Enforce publish-time ordering
        self.verify_publish_prerequisites(publishing_job_id)

        job = self.db.query(PublishingQueue).filter(PublishingQueue.id == publishing_job_id).first()
        job.status = "published"
        job.published_at = datetime.utcnow()
        job.hold_reason = None
        job.external_id = clean_id or clean_url.split("/")[-1].split("?")[0]
        job.permalink = clean_url or f"https://youtube.com/shorts/{job.external_id}"

        self.db.commit()
        self.db.refresh(job)

        audit = PublishAuditLog(
            publishing_job_id=job.id,
            episode_variant_id=job.episode_variant_id,
            platform=job.platform,
            action="published",
            actor=actor,
            details_json=json.dumps({
                "external_id": job.external_id,
                "permalink": job.permalink,
                "published_at": job.published_at.isoformat(),
            })
        )
        self.db.add(audit)
        self.db.commit()

        return job

    def schedule_batch_interleaved(
        self,
        story_ids: List[str],
        platform: str = "manual",
        cadence_mode: str = "standard",
        made_for_kids: int = 0,
        language: str = "ta"
    ) -> List[PublishingQueue]:
        """
        Interleaves episodes across active stories in round-robin fashion:
        Slot 1: Story 1 (Ep 1)
        Slot 2: Story 2 (Ep 1)
        Slot 3: Story 3 (Ep 1)
        Slot 4: Story 1 (Ep 2)...
        Rule from spec: If a story's next episode is NOT approved, skip to the next story.
        """
        now = datetime.utcnow()
        queued_jobs = []
        current_time = now

        for ep_num in range(1, 8):
            for s_id in story_ids:
                ep = self.db.query(Episode).filter(
                    Episode.story_id == s_id,
                    Episode.episode_number == ep_num
                ).first()
                if not ep:
                    continue

                var = self.db.query(EpisodeVariant).filter(
                    EpisodeVariant.episode_id == ep.id,
                    EpisodeVariant.language == language
                ).first()

                # If this story's next episode is not yet approved, skip to next story!
                if not var or var.status != "approved" or not var.approval_render_hash:
                    logger.info(f"Skipping Story {s_id} Ep {ep_num}: not yet approved.")
                    continue

                # Advance slot (12h standard, 8h turbo)
                interval_hours = 8 if cadence_mode == "turbo" else 12
                current_time = current_time + timedelta(hours=interval_hours)

                try:
                    job = self.dispatch_to_queue(
                        episode_variant_id=var.id,
                        platform=platform,
                        made_for_kids=made_for_kids,
                        cadence_mode=cadence_mode,
                        scheduled_for=current_time
                    )
                    queued_jobs.append(job)
                except Exception as e:
                    logger.warning(f"Could not dispatch Story {s_id} Ep {ep_num}: {e}")

        return queued_jobs

    def _calculate_next_slot(self, story_id: str, platform: str, cadence_mode: str) -> datetime:
        """Calculates next publish slot based on 1-2/day standard or 3/day turbo."""
        now = datetime.utcnow()
        latest_job = self.db.query(PublishingQueue).filter(
            PublishingQueue.platform == platform,
            PublishingQueue.scheduled_for != None
        ).order_by(PublishingQueue.scheduled_for.desc()).first()

        base_time = latest_job.scheduled_for if latest_job and latest_job.scheduled_for > now else now

        if cadence_mode == "turbo":
            return base_time + timedelta(hours=8)
        else:
            return base_time + timedelta(hours=12)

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
            # Calculate display IST time (+05:30)
            sched_utc = q.scheduled_for
            sched_ist_str = None
            if sched_utc:
                sched_ist = sched_utc + timedelta(hours=5, minutes=30)
                sched_ist_str = sched_ist.strftime("%Y-%m-%d %H:%M IST")

            queue_list.append({
                "id": q.id,
                "story_id": st.id,
                "story_title": st.title,
                "episode_number": ep.episode_number,
                "episode_title": ep.title,
                "language": var.language,
                "platform": q.platform,
                "status": q.status,
                "hold_reason": q.hold_reason,
                "scheduled_for": q.scheduled_for.isoformat() if q.scheduled_for else None,
                "scheduled_for_ist": sched_ist_str,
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
