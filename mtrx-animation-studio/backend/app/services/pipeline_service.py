"""
MTRX Animation Studio - Episode Production Pipeline Service
Coordinates asset generation (Pollinations/Local images, Piper/Edge audio),
layered compositing, ASS subtitle burning, and FFmpeg vertical video rendering.
Enforces story isolation, approval binding, and Tamil review gates.
"""

import json
import hashlib
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from app.config import settings
from app.models import (
    EpisodeVariant, Episode, Story, Scene, SceneCharacterLayer,
    Character, CharacterExpression, AudioTrack, Subtitle, VideoRender, ReviewLog,
    PublishingQueue, PublishAuditLog
)
from app.engines.image import get_image_adapter
from app.engines.voice import get_voice_adapter
from app.engines.animation.compositor import LayeredCompositor
from app.engines.animation.video_renderer import VideoRenderer
from app.engines.subtitle.ass_generator import ASSSubtitleGenerator
from app.services.story_service import StoryService

logger = logging.getLogger(__name__)


class ReviewGateBlockedError(Exception):
    """Raised when an unapproved variant attempts asset or video production."""
    pass


class PipelineService:
    def __init__(
        self,
        db: Session,
        image_adapter=None,
        voice_adapter=None,
    ):
        self.db = db
        self.image_adapter = image_adapter or get_image_adapter()
        self.voice_adapter = voice_adapter or get_voice_adapter()
        self.compositor = LayeredCompositor()
        self.renderer = VideoRenderer()
        self.subtitle_gen = ASSSubtitleGenerator()
        self.storage_root = Path(settings.STORAGE_PATH)

    def produce_episode_variant(
        self,
        episode_variant_id: str,
        force_re_render: bool = False,
    ) -> Dict[str, Any]:
        """
        Executes end-to-end production for an episode variant.
        Steps:
          1. Validate variant & check Tamil review gate if ta.
          2. Ensure scenes exist.
          3. Generate background plates & composite frames.
          4. Synthesize voice audio track.
          5. Generate ASS subtitles.
          6. Render vertical video (1080x1920 MP4) via FFmpeg.
          7. Register VideoRender and update variant status.
        """
        variant = self.db.query(EpisodeVariant).filter(
            EpisodeVariant.id == episode_variant_id
        ).first()
        if not variant:
            raise ValueError(f"EpisodeVariant {episode_variant_id} not found")

        episode = self.db.query(Episode).filter(Episode.id == variant.episode_id).first()
        story = self.db.query(Story).filter(Story.id == episode.story_id).first()

        # 1. Ensure scenes exist so scripts and narration are available
        scenes = self.db.query(Scene).filter(
            Scene.story_id == story.id,
            Scene.episode_id == episode.id
        ).order_by(Scene.scene_number.asc()).all()

        if not scenes:
            story_svc = StoryService(self.db)
            scenes = story_svc.generate_scenes_for_episode(story.id, episode.id)

        # 2. Check Tamil Review Gate if language is Tamil
        if variant.language == "ta":
            current_script_hash = self.get_variant_script_hash(variant)
            latest_review = self.db.query(ReviewLog).filter(
                ReviewLog.episode_variant_id == variant.id,
                ReviewLog.stage == "tamil_review",
            ).order_by(ReviewLog.created_at.desc()).first()

            if not latest_review:
                logger.warning(f"Variant {variant.id} blocked by Tamil Review Gate: no review found for stage 'tamil_review'.")
                variant.status = "tamil_review_pending"
                self.db.commit()
                raise ReviewGateBlockedError(
                    f"Tamil Review Gate Blocked: Variant {variant.id} has no approved review for stage 'tamil_review'. "
                    "Explicit human review approval for 'tamil_review' stage is required before asset generation."
                )

            if latest_review.decision != "approved":
                logger.warning(f"Variant {variant.id} blocked by Tamil Review Gate: latest decision is '{latest_review.decision}'.")
                variant.status = "script_needs_review" if latest_review.decision == "rejected" else "tamil_review_pending"
                self.db.commit()
                raise ReviewGateBlockedError(
                    f"Tamil Review Gate Blocked: Latest review decision is '{latest_review.decision}'. "
                    "Explicit human 'approved' decision required."
                )

            if latest_review.script_hash and latest_review.script_hash != current_script_hash:
                logger.warning(f"Variant {variant.id} blocked by Tamil Review Gate: script was edited after review.")
                variant.status = "tamil_review_pending"
                self.db.commit()
                raise ReviewGateBlockedError(
                    f"Tamil Review Gate Blocked: Tamil script was modified after review approval "
                    f"(approved: {latest_review.script_hash[:8]}, current: {current_script_hash[:8]}). Re-review required."
                )

        # 3. Generate background plates and composite frames
        variant.status = "generating_assets"
        self.db.commit()

        scenes_dir = self.storage_root / "scenes" / story.id / episode.id
        scenes_dir.mkdir(parents=True, exist_ok=True)

        scene_render_inputs = []
        dialogues = []
        cumulative_time = 0.0

        for scene in scenes:
            # Generate or verify background image
            bg_path = scenes_dir / f"scene_{scene.scene_number:02d}_bg.png"
            if not bg_path.exists() or force_re_render:
                self.image_adapter.generate_scene_background(
                    prompt=scene.background_prompt,
                    output_path=str(bg_path),
                    width=1080,
                    height=1920,
                )
                scene.background_image_path = str(bg_path)

            # Gather character layers for this scene
            layers = self.db.query(SceneCharacterLayer).filter(
                SceneCharacterLayer.story_id == story.id,
                SceneCharacterLayer.scene_id == scene.id
            ).all()

            layer_dicts = []
            for lyr in layers:
                # Find character cutout path
                expr = self.db.query(CharacterExpression).filter(
                    CharacterExpression.character_id == lyr.character_id,
                    CharacterExpression.expression_name == lyr.expression_name
                ).first()
                cutout_p = expr.png_file_path if expr else None

                char_rec = self.db.query(Character).filter(Character.id == lyr.character_id).first()
                char_name = char_rec.name if char_rec else "Hero"

                layer_dicts.append({
                    "cutout_path": cutout_p,
                    "character_name": char_name,
                    "expression_name": lyr.expression_name,
                    "position_x": lyr.position_x,
                    "position_y": lyr.position_y,
                    "scale": lyr.scale,
                    "z_index": lyr.z_index,
                })

            # Composite character layers over background
            composite_path = scenes_dir / f"scene_{scene.scene_number:02d}_composite.png"
            self.compositor.composite_scene(
                background_image_path=str(bg_path),
                character_layers=layer_dicts,
                output_path=str(composite_path),
            )

            scene_dur = scene.duration_seconds or 8.0
            scene_render_inputs.append({
                "image_path": str(composite_path),
                "duration_seconds": scene_dur,
                "camera_motion": scene.camera_motion or "zoom_in",
            })

            # Prepare narration dialogue for subtitle
            narration = scene.narration_text_ta if variant.language == "ta" else scene.narration_text_en
            if narration:
                dialogues.append({
                    "start_seconds": cumulative_time,
                    "end_seconds": cumulative_time + scene_dur,
                    "text": narration,
                })
            cumulative_time += scene_dur

        self.db.commit()

        # 4. Synthesize voice audio track
        audio_dir = self.storage_root / "audio" / story.id
        audio_dir.mkdir(parents=True, exist_ok=True)
        narration_wav = audio_dir / f"{variant.id}_narration.wav"

        # Combine all narration text for the variant
        all_narrations = [
            (s.narration_text_ta if variant.language == "ta" else s.narration_text_en) or ""
            for s in scenes
        ]
        full_script = " ".join([t for t in all_narrations if t])

        synth_result = self.voice_adapter.synthesize_narration(
            text=full_script,
            language=variant.language,
            output_path=str(narration_wav),
        )

        # Register or update AudioTrack
        audio_rec = self.db.query(AudioTrack).filter(
            AudioTrack.episode_variant_id == variant.id
        ).first()
        src_type = "piper_tts" if variant.language == "ta" else "edge_tts"
        if not audio_rec:
            audio_rec = AudioTrack(
                episode_variant_id=variant.id,
                source_type=src_type,
                file_path=str(narration_wav),
                duration_seconds=synth_result["duration_seconds"],
                sample_rate=synth_result.get("sample_rate", 22050),
                asset_hash=hashlib.sha256(narration_wav.read_bytes()).hexdigest(),
            )
            self.db.add(audio_rec)
        else:
            audio_rec.file_path = str(narration_wav)
            audio_rec.duration_seconds = synth_result["duration_seconds"]
            audio_rec.source_type = src_type
            audio_rec.asset_hash = hashlib.sha256(narration_wav.read_bytes()).hexdigest()

        # Adjust total scene time to match audio if audio is longer
        if synth_result["duration_seconds"] > cumulative_time:
            scale_factor = synth_result["duration_seconds"] / cumulative_time
            for item in scene_render_inputs:
                item["duration_seconds"] *= scale_factor
            for d in dialogues:
                d["start_seconds"] *= scale_factor
                d["end_seconds"] *= scale_factor

        # 5. Generate ASS subtitles
        sub_dir = self.storage_root / "subtitles" / story.id
        sub_dir.mkdir(parents=True, exist_ok=True)
        sub_ass = sub_dir / f"{variant.id}_subs.ass"
        sub_srt = sub_dir / f"{variant.id}_subs.srt"

        self.subtitle_gen.generate_ass(
            dialogues=dialogues,
            output_path=str(sub_ass),
            language=variant.language,
        )
        if not sub_srt.exists():
            sub_srt.write_text("1\n00:00:00,000 --> 00:00:05,000\nSubtitles\n", encoding="utf-8")

        sub_rec = self.db.query(Subtitle).filter(
            Subtitle.episode_variant_id == variant.id
        ).first()
        if not sub_rec:
            sub_rec = Subtitle(
                episode_variant_id=variant.id,
                ass_path=str(sub_ass),
                srt_path=str(sub_srt),
            )
            self.db.add(sub_rec)
        else:
            sub_rec.ass_path = str(sub_ass)
            sub_rec.srt_path = str(sub_srt)

        # 6. Render video
        variant.status = "rendering"
        self.db.commit()

        render_dir = self.storage_root / "renders" / story.id
        render_dir.mkdir(parents=True, exist_ok=True)
        timestamp_str = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        video_mp4 = render_dir / f"{variant.id}_{timestamp_str}.mp4"

        render_result = self.renderer.render_episode(
            scene_renders=scene_render_inputs,
            audio_path=str(narration_wav),
            subtitle_path=str(sub_ass),
            output_video_path=str(video_mp4),
        )

        # Supersede any older renders for this variant
        self.db.query(VideoRender).filter(
            VideoRender.episode_variant_id == variant.id,
            VideoRender.superseded_at == None
        ).update({"superseded_at": datetime.utcnow()})

        # Register new VideoRender
        render_rec = VideoRender(
            episode_variant_id=variant.id,
            file_path=render_result["file_path"],
            width=1080,
            height=1920,
            duration_seconds=render_result["duration_seconds"],
            fps=int(render_result["fps"]),
            video_codec=render_result["encoder_used"],
            audio_codec="aac",
            file_size_bytes=render_result["file_size_bytes"],
            asset_hash=render_result["file_hash"],
            is_validated=True,
            validation_report=f"Encoded with {render_result['encoder_used']}, 1080x1920 @ 30 FPS",
            rendered_at=datetime.utcnow(),
        )
        self.db.add(render_rec)

        # Invalidate any prior approval because a new render was produced
        variant.status = "needs_review"
        variant.approved_by = None
        variant.approved_at = None
        variant.approval_render_hash = None

        # Hold any active queued jobs for this variant so the obsolete render is never published!
        active_jobs = self.db.query(PublishingQueue).filter(
            PublishingQueue.episode_variant_id == variant.id,
            PublishingQueue.status.in_(["queued", "publishing"])
        ).all()
        for q_job in active_jobs:
            q_job.status = "held"
            q_job.hold_reason = "Re-render produced: new render requires re-approval before publishing"
            audit = PublishAuditLog(
                publishing_job_id=q_job.id,
                episode_variant_id=variant.id,
                platform=q_job.platform,
                action="job_held",
                actor="system_guard",
                details_json=json.dumps({
                    "reason": q_job.hold_reason,
                    "new_render_hash": render_rec.asset_hash,
                    "re_rendered_at": datetime.utcnow().isoformat()
                })
            )
            self.db.add(audit)

        self.db.commit()

        return {
            "status": "success",
            "variant_id": variant.id,
            "render_id": render_rec.id,
            "video_path": render_result["file_path"],
            "file_hash": render_result["file_hash"],
            "duration_seconds": render_result["duration_seconds"],
            "encoder": render_result["encoder_used"],
            "resolution": "1080x1920",
        }

    def get_variant_script_hash(self, variant: EpisodeVariant) -> str:
        """Calculates SHA-256 hash of all narration text for the variant's language."""
        scenes = self.db.query(Scene).filter(
            Scene.episode_id == variant.episode_id
        ).order_by(Scene.scene_number.asc()).all()
        all_narrations = [
            (s.narration_text_ta if variant.language == "ta" else s.narration_text_en) or ""
            for s in scenes
        ]
        full_script = " ".join([t for t in all_narrations if t])
        return hashlib.sha256(full_script.encode("utf-8")).hexdigest()

    def invalidate_variant_approval(self, variant_id: str, reason: str = "Language asset modified"):
        """
        Invalidates approval for this specific variant and immediately places
        any active queued jobs on HOLD to prevent publishing an invalidated render.
        """
        variant = self.db.query(EpisodeVariant).filter(
            EpisodeVariant.id == variant_id
        ).first()
        if variant:
            variant.status = "needs_review"
            variant.approved_by = None
            variant.approved_at = None
            variant.approval_render_hash = None

            # Hold any active queued publishing jobs
            active_jobs = self.db.query(PublishingQueue).filter(
                PublishingQueue.episode_variant_id == variant_id,
                PublishingQueue.status.in_(["queued", "publishing"])
            ).all()

            for q_job in active_jobs:
                q_job.status = "held"
                q_job.hold_reason = f"Approval invalidated after queueing: {reason}"
                audit = PublishAuditLog(
                    publishing_job_id=q_job.id,
                    episode_variant_id=variant_id,
                    platform=q_job.platform,
                    action="job_held",
                    actor="system_guard",
                    details_json=json.dumps({
                        "reason": q_job.hold_reason,
                        "invalidated_at": datetime.utcnow().isoformat()
                    })
                )
                self.db.add(audit)

            self.db.commit()

    def invalidate_episode_approvals(self, episode_id: str, reason: str = "Visual asset modified"):
        """Invalidates approvals for ALL language variants of this episode and holds active queue jobs."""
        variants = self.db.query(EpisodeVariant).filter(
            EpisodeVariant.episode_id == episode_id
        ).all()
        for var in variants:
            self.invalidate_variant_approval(var.id, reason=reason)

    def replace_scene_image(
        self,
        scene_id: str,
        new_image_path: str,
    ) -> Scene:
        """Replaces scene background plate and invalidates downstream approvals for both language variants."""
        scene = self.db.query(Scene).filter(Scene.id == scene_id).first()
        if not scene:
            raise ValueError(f"Scene {scene_id} not found")

        scene.background_image_path = new_image_path
        self.invalidate_episode_approvals(scene.episode_id, reason=f"Scene {scene.scene_number} background image changed")
        self.db.commit()
        self.db.refresh(scene)
        return scene

    def update_scene_script(
        self,
        scene_id: str,
        narration_text_ta: Optional[str] = None,
        narration_text_en: Optional[str] = None,
    ) -> Scene:
        """Updates scene narration script and invalidates ONLY the affected language variant approval."""
        scene = self.db.query(Scene).filter(Scene.id == scene_id).first()
        if not scene:
            raise ValueError(f"Scene {scene_id} not found")

        ta_changed = False
        en_changed = False

        if narration_text_ta is not None and narration_text_ta != scene.narration_text_ta:
            scene.narration_text_ta = narration_text_ta
            ta_changed = True
        if narration_text_en is not None and narration_text_en != scene.narration_text_en:
            scene.narration_text_en = narration_text_en
            en_changed = True

        variants = self.db.query(EpisodeVariant).filter(
            EpisodeVariant.episode_id == scene.episode_id
        ).all()
        for v in variants:
            if v.language == "ta" and ta_changed:
                self.invalidate_variant_approval(v.id, reason=f"Scene {scene.scene_number} Tamil script edited")
            elif v.language == "en" and en_changed:
                self.invalidate_variant_approval(v.id, reason=f"Scene {scene.scene_number} English script edited")

        self.db.commit()
        self.db.refresh(scene)
        return scene

    def replace_audio_track(
        self,
        variant_id: str,
        new_audio_path: str,
        duration_seconds: float,
        source_type: str = "imported_audio",
    ) -> AudioTrack:
        """Replaces voice track for a variant and invalidates only that variant's approval."""
        variant = self.db.query(EpisodeVariant).filter(EpisodeVariant.id == variant_id).first()
        if not variant:
            raise ValueError(f"EpisodeVariant {variant_id} not found")

        audio_rec = self.db.query(AudioTrack).filter(
            AudioTrack.episode_variant_id == variant_id
        ).first()
        p = Path(new_audio_path)
        asset_hash = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "hash_imported"

        if not audio_rec:
            audio_rec = AudioTrack(
                episode_variant_id=variant_id,
                source_type=source_type,
                file_path=new_audio_path,
                duration_seconds=duration_seconds,
                sample_rate=22050,
                asset_hash=asset_hash,
            )
            self.db.add(audio_rec)
        else:
            audio_rec.file_path = new_audio_path
            audio_rec.duration_seconds = duration_seconds
            audio_rec.source_type = source_type
            audio_rec.asset_hash = asset_hash

        self.invalidate_variant_approval(variant_id, reason="Audio track replaced")
        self.db.commit()
        self.db.refresh(audio_rec)
        return audio_rec

    def update_subtitles(
        self,
        variant_id: str,
        ass_path: str,
        srt_path: Optional[str] = None,
    ) -> Subtitle:
        """Updates subtitles for a variant and invalidates only that variant's approval."""
        variant = self.db.query(EpisodeVariant).filter(EpisodeVariant.id == variant_id).first()
        if not variant:
            raise ValueError(f"EpisodeVariant {variant_id} not found")

        sub_rec = self.db.query(Subtitle).filter(
            Subtitle.episode_variant_id == variant_id
        ).first()
        if not sub_rec:
            sub_rec = Subtitle(
                episode_variant_id=variant_id,
                ass_path=ass_path,
                srt_path=srt_path or ass_path,
            )
            self.db.add(sub_rec)
        else:
            sub_rec.ass_path = ass_path
            if srt_path:
                sub_rec.srt_path = srt_path

        self.invalidate_variant_approval(variant_id, reason="Subtitles updated")
        self.db.commit()
        self.db.refresh(sub_rec)
        return sub_rec

    def replace_expression_png(
        self,
        character_id: str,
        expression_name: str,
        new_png_path: str,
    ) -> CharacterExpression:
        """Updates character expression PNG and invalidates all episode renders featuring this character (visual change)."""
        expr = self.db.query(CharacterExpression).filter(
            CharacterExpression.character_id == character_id,
            CharacterExpression.expression_name == expression_name
        ).first()
        if not expr:
            raise ValueError(f"Expression {expression_name} for character {character_id} not found")

        expr.png_file_path = new_png_path

        layers = self.db.query(SceneCharacterLayer).filter(
            SceneCharacterLayer.character_id == character_id,
            SceneCharacterLayer.expression_name == expression_name
        ).all()
        invalidated_episodes = set()
        for layer in layers:
            scene = self.db.query(Scene).filter(Scene.id == layer.scene_id).first()
            if scene and scene.episode_id not in invalidated_episodes:
                self.invalidate_episode_approvals(scene.episode_id, reason=f"Expression {expression_name} PNG replaced")
                invalidated_episodes.add(scene.episode_id)

        self.db.commit()
        self.db.refresh(expr)
        return expr

    def update_scene_layer(
        self,
        layer_id: str,
        expression_name: Optional[str] = None,
        position_x: Optional[int] = None,
        position_y: Optional[int] = None,
        scale: Optional[float] = None,
    ) -> SceneCharacterLayer:
        """Updates a character compositing layer and invalidates downstream approvals for both language variants."""
        layer = self.db.query(SceneCharacterLayer).filter(SceneCharacterLayer.id == layer_id).first()
        if not layer:
            raise ValueError(f"SceneCharacterLayer {layer_id} not found")

        if expression_name:
            layer.expression_name = expression_name
        if position_x is not None:
            layer.position_x = position_x
        if position_y is not None:
            layer.position_y = position_y
        if scale is not None:
            layer.scale = scale

        scene = self.db.query(Scene).filter(Scene.id == layer.scene_id).first()
        if scene:
            self.invalidate_episode_approvals(scene.episode_id, reason=f"Scene {scene.scene_number} character layer modified")

        self.db.commit()
        self.db.refresh(layer)
        return layer
