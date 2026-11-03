"""
MTRX Animation Studio - Review & Quality Gate Service
Enforces explicit human approval gates for Tamil script/pronunciation and video renders.
"""

from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models import EpisodeVariant, VideoRender, ReviewLog


class ReviewService:
    def __init__(self, db: Session):
        self.db = db

    def submit_review(
        self,
        variant_id: str,
        stage: str,  # 'tamil_review', 'script_review', 'english_review', 'render_review'
        reviewer: str,
        decision: str,  # 'approved', 'rejected', 'changes_requested'
        notes: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Records a review decision in review_log and transitions variant state accordingly."""
        variant = self.db.query(EpisodeVariant).filter(EpisodeVariant.id == variant_id).first()
        if not variant:
            raise ValueError(f"EpisodeVariant {variant_id} not found")

        # 1. Log review record
        review_entry = ReviewLog(
            episode_variant_id=variant.id,
            stage=stage,
            reviewer=reviewer,
            decision=decision,
            notes=notes,
        )
        self.db.add(review_entry)

        # 2. State transitions based on stage & decision
        if stage in ["tamil_review", "script_review"]:
            if decision == "approved":
                # Unlock production
                variant.status = "generating_assets"
            elif decision == "rejected":
                variant.status = "script_needs_review"
            elif decision == "changes_requested":
                variant.status = "tamil_review_pending" if stage == "tamil_review" else "script_needs_review"

        elif stage == "render_review":
            if decision == "approved":
                if variant.degraded and not (notes and "OVERRIDE_DEGRADED" in notes.upper()):
                    raise ValueError(
                        f"Approval Blocked: Variant is degraded ('{variant.degraded_reason}'). "
                        "Approval requires explicit human override with OVERRIDE_DEGRADED in review notes."
                    )

                current_render = self.db.query(VideoRender).filter(
                    VideoRender.episode_variant_id == variant.id,
                    VideoRender.superseded_at == None
                ).order_by(VideoRender.rendered_at.desc()).first()
                if not current_render:
                    raise ValueError("Cannot approve variant: No current video render found.")

                variant.status = "approved"
                variant.approved_by = reviewer
                variant.approved_at = datetime.utcnow()
                variant.approval_render_hash = current_render.asset_hash
            elif decision == "rejected":
                variant.status = "render_failed"
                variant.approved_by = None
                variant.approved_at = None
                variant.approval_render_hash = None
            elif decision == "changes_requested":
                variant.status = "needs_review"
                variant.approved_by = None
                variant.approved_at = None
                variant.approval_render_hash = None

        self.db.commit()
        self.db.refresh(variant)

        return {
            "variant_id": variant.id,
            "status": variant.status,
            "stage": stage,
            "decision": decision,
            "reviewer": reviewer,
            "approved_render_hash": variant.approval_render_hash,
            "notes": notes,
        }
