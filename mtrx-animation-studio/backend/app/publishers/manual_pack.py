"""
MTRX Animation Studio - Manual Publish Pack Generator
Creates a self-contained distribution ZIP bundle for YouTube Shorts and Instagram Reels,
including the 1080x1920 MP4, thumbnail, platform-specific metadata, ready-to-paste descriptions,
mandatory AI disclosure, and CC-BY-4.0 voice attribution.
"""

import json
import zipfile
import logging
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from app.config import settings
from app.models import (
    PublishingQueue, EpisodeVariant, VideoRender, Episode, Story,
    PublishMetadata, PublishAuditLog
)
from app.services.distribution_service import (
    DistributionService, validate_platform_metadata
)

logger = logging.getLogger(__name__)

VOICE_ATTRIBUTION_TEXT = "Voice synthesized using Piper TTS (Rasa dataset, AI4Bharat, CC-BY-4.0)"
AI_DISCLOSURE_TEXT = "Contains AI-generated content (Pollinations AI, Piper TTS, MTRX Animation Studio)"


class ManualPublishPackGenerator:
    """Generates complete, publication-ready ZIP archives for manual distribution."""

    def __init__(self, db: Session):
        self.db = db
        self.storage_root = Path(settings.STORAGE_PATH)
        self.ffmpeg_bin = settings.FFMPEG_BINARY_PATH

    def extract_thumbnail(self, video_path: str, output_thumb_path: str) -> bool:
        """Extracts a 1080x1920 JPEG thumbnail from the video at t=1.0s using FFmpeg."""
        out_p = Path(output_thumb_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        try:
            cmd = [
                self.ffmpeg_bin,
                "-y",
                "-ss", "00:00:01.000",
                "-i", str(Path(video_path).resolve()),
                "-vframes", "1",
                "-q:v", "2",
                str(out_p.resolve())
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            return res.returncode == 0 and out_p.exists() and out_p.stat().st_size > 0
        except Exception as e:
            logger.warning(f"FFmpeg thumbnail extraction failed: {e}")
            return False

    def generate_pack(self, publishing_job_id: str, actor: str = "studio_director") -> Dict[str, Any]:
        """
        Generates the Manual Publish Pack for a given publishing queue job.
        """
        job = self.db.query(PublishingQueue).filter(PublishingQueue.id == publishing_job_id).first()
        if not job:
            raise ValueError(f"PublishingQueue job {publishing_job_id} not found")

        variant = self.db.query(EpisodeVariant).filter(EpisodeVariant.id == job.episode_variant_id).first()
        if not variant:
            raise ValueError(f"EpisodeVariant {job.episode_variant_id} not found")

        render = self.db.query(VideoRender).filter(VideoRender.id == job.video_render_id).first()
        if not render:
            raise ValueError(f"VideoRender {job.video_render_id} not found")

        video_path = Path(render.file_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found at {render.file_path}")

        episode = self.db.query(Episode).filter(Episode.id == variant.episode_id).first()
        story = self.db.query(Story).filter(Story.id == episode.story_id).first()

        # Find or create default PublishMetadata
        meta = self.db.query(PublishMetadata).filter(
            PublishMetadata.episode_variant_id == variant.id,
            PublishMetadata.platform == job.platform
        ).first()

        lang_label = "Tamil" if variant.language == "ta" else "English"
        default_title = f"{story.title} - Ep {episode.episode_number}: {episode.title} ({lang_label})"
        default_desc = (
            f"{episode.summary or story.description}\n\n"
            f"Series: {story.title} (Episode {episode.episode_number} of {story.target_episodes})\n"
            f"Genre: {story.genre} | Style: {story.visual_style}"
        )
        tags_str = f"#MTRX #Animation #{story.genre.replace(' ', '')} #{lang_label}Shorts #Shorts #Reels"

        title = meta.title if meta else default_title
        description = meta.description if meta else default_desc
        tags = meta.tags if (meta and meta.tags) else tags_str
        privacy = meta.privacy_status if meta else "private"

        # 1. Enforce publish-time ordering check before packaging
        dist_svc = DistributionService(self.db)
        dist_svc.verify_publish_prerequisites(publishing_job_id)

        # 2. Validate metadata character limits
        validate_platform_metadata(job.platform, title, description, tags)

        # Output pack directory & zip path
        packs_dir = self.storage_root / "publish_packs" / story.id
        packs_dir.mkdir(parents=True, exist_ok=True)
        zip_path = packs_dir / f"{variant.id}_{job.platform}_publish_pack.zip"

        # Create temporary working directory for pack contents
        temp_pack_dir = packs_dir / f"tmp_{variant.id}_{job.platform}"
        temp_pack_dir.mkdir(parents=True, exist_ok=True)

        try:
            # 1. Extract thumbnail
            thumb_path = temp_pack_dir / "thumbnail.jpg"
            thumb_ok = self.extract_thumbnail(str(video_path), str(thumb_path))
            if not thumb_ok:
                # Fallback: create empty placeholder or copy from scene
                thumb_path.write_bytes(b"")

            # 2. Build metadata.json
            metadata_dict = {
                "project": "MTRX Animation Studio",
                "story": {
                    "id": story.id,
                    "title": story.title,
                    "genre": story.genre,
                    "visual_style": story.visual_style,
                },
                "episode": {
                    "id": episode.id,
                    "episode_number": episode.episode_number,
                    "title": episode.title,
                    "is_finale": episode.is_finale,
                },
                "variant": {
                    "id": variant.id,
                    "language": variant.language,
                    "degraded": variant.degraded,
                    "degraded_reason": variant.degraded_reason,
                    "approval_render_hash": variant.approval_render_hash,
                },
                "video": {
                    "render_id": render.id,
                    "resolution": f"{render.width}x{render.height}",
                    "duration_seconds": render.duration_seconds,
                    "fps": render.fps,
                    "video_codec": render.video_codec,
                    "audio_codec": render.audio_codec,
                    "asset_hash": render.asset_hash,
                    "file_size_bytes": render.file_size_bytes,
                },
                "publishing": {
                    "platform": job.platform,
                    "title": title,
                    "description": description,
                    "tags": [t.strip() for t in tags.split(",") if t.strip()] if "," in tags else tags.split(),
                    "privacy_status": privacy,
                    "made_for_kids": bool(job.made_for_kids),
                    "contains_synthetic_media": True,
                },
                "compliance": {
                    "ai_disclosure": AI_DISCLOSURE_TEXT,
                    "voice_attribution": VOICE_ATTRIBUTION_TEXT,
                    "license": "CC-BY-4.0",
                },
                "generated_at": datetime.utcnow().isoformat(),
            }
            meta_file = temp_pack_dir / "metadata.json"
            meta_file.write_text(json.dumps(metadata_dict, indent=2, ensure_ascii=False), encoding="utf-8")

            # 3. Build description.txt
            description_text = (
                f"{title}\n\n"
                f"{description}\n\n"
                f"{tags}\n\n"
                f"---\n"
                f"Disclosure: {AI_DISCLOSURE_TEXT}\n"
                f"Audio Attribution: {VOICE_ATTRIBUTION_TEXT}\n"
            )
            desc_file = temp_pack_dir / "description.txt"
            desc_file.write_text(description_text, encoding="utf-8")

            # 4. Build upload_checklist.txt
            checklist_text = (
                f"MTRX ANIMATION STUDIO - MANUAL PUBLISH CHECKLIST\n"
                f"=================================================\n"
                f"Story: {story.title}\n"
                f"Episode: {episode.episode_number} - {episode.title}\n"
                f"Language: {lang_label}\n"
                f"Platform Target: {job.platform.upper()}\n"
                f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}\n\n"
                f"STEPS FOR MANUAL PUBLISHING:\n"
                f"1. Open {job.platform.capitalize()} Creator Studio / App.\n"
                f"2. Upload 'video_1080x1920.mp4' from this package.\n"
                f"3. Upload 'thumbnail.jpg' as the video preview/cover.\n"
                f"4. Copy Title & Description from 'description.txt'.\n"
                f"5. Made for Kids: Set to {'YES' if job.made_for_kids == 1 else 'NO'}.\n"
                f"6. Altered/Synthetic Media: Check YES ('Sound or visuals were significantly edited or generated digitally').\n"
                f"7. Visibility: Set to {privacy.upper()}.\n"
                f"8. CC-BY-4.0 Attribution: Verify Piper Rasa voice attribution is preserved in the description.\n"
                f"9. Once published, enter the public video link in MTRX Studio to complete the audit record.\n"
            )
            check_file = temp_pack_dir / "upload_checklist.txt"
            check_file.write_text(checklist_text, encoding="utf-8")

            # 5. Pack into ZIP archive
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
                # Add video file
                zipf.write(video_path, arcname="video_1080x1920.mp4")
                # Add thumbnail if exists
                if thumb_path.exists() and thumb_path.stat().st_size > 0:
                    zipf.write(thumb_path, arcname="thumbnail.jpg")
                # Add text/json files
                zipf.write(meta_file, arcname="metadata.json")
                zipf.write(desc_file, arcname="description.txt")
                zipf.write(check_file, arcname="upload_checklist.txt")

            zip_size = zip_path.stat().st_size

            # 6. Update job status to 'needs_manual'
            job.status = "needs_manual"
            job.permalink = f"file:///{str(zip_path).replace(chr(92), '/')}"
            self.db.commit()

            # 7. Write to append-only PublishAuditLog
            audit_entry = PublishAuditLog(
                publishing_job_id=job.id,
                episode_variant_id=variant.id,
                platform=job.platform,
                action="manual_export",
                actor=actor,
                details_json=json.dumps({
                    "zip_file": str(zip_path),
                    "zip_size_bytes": zip_size,
                    "video_hash": render.asset_hash,
                    "attribution": VOICE_ATTRIBUTION_TEXT,
                    "exported_at": datetime.utcnow().isoformat(),
                })
            )
            self.db.add(audit_entry)
            self.db.commit()

            return {
                "status": "success",
                "publishing_job_id": job.id,
                "zip_path": str(zip_path),
                "zip_size_bytes": zip_size,
                "platform": job.platform,
                "title": title,
                "voice_attribution": VOICE_ATTRIBUTION_TEXT,
            }

        finally:
            # Clean up temporary directory
            for f in temp_pack_dir.glob("*"):
                try:
                    f.unlink()
                except Exception:
                    pass
            try:
                temp_pack_dir.rmdir()
            except Exception:
                pass
