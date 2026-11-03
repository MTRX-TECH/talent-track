"""
MTRX Animation Studio - Day 2 Production Pipeline & Engine Tests
Verifies:
1. Story Engine 7-Episode Arc & Scene Generation
2. Image Engine & Rate-Limited Adapters
3. Piper Tamil Voice Engine & Probe
4. Layered Compositor (cutout over background plate)
5. ASS Subtitle Generator (bilingual margins & styles)
6. FFmpeg Vertical Video Rendering (1080x1920, 30 FPS, dynamic motion)
7. Tamil Review Gate Enforcement & Render Approval Binding
8. Image Replacement & Approval Invalidation
"""

import os
import pytest
from pathlib import Path
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import (
    Story, StoryBible, Episode, EpisodeVariant, Scene, SceneCharacterLayer,
    Character, CharacterExpression, VideoRender, ReviewLog
)
from app.services.story_service import StoryService
from app.services.pipeline_service import PipelineService, ReviewGateBlockedError
from app.services.review_service import ReviewService
from app.engines.image.local import LocalMockImageAdapter
from app.engines.voice.piper import PiperVoiceAdapter
from app.engines.animation.compositor import LayeredCompositor
from app.engines.subtitle.ass_generator import ASSSubtitleGenerator
from app.engines.animation.video_renderer import VideoRenderer
from app.utils.media_probe import probe_media


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.close()


def test_story_engine_7_episode_arc_and_scenes(db: Session):
    """Verifies that StoryService generates a 7-episode arc with continuity and scenes."""
    story_svc = StoryService(db)
    story = story_svc.create_story_with_bible(
        title="Chronicles of Kaveri",
        description="A young explorer discovers ancient water purification technology in future Thanjavur.",
        genre="Sci-Fi Adventure",
        visual_style="Cyber-Tamil Anime",
        primary_language="ta",
    )
    assert story.id is not None

    # Generate 7-episode arc
    episodes = story_svc.generate_7_episode_arc(story.id)
    assert len(episodes) == 7

    # Check episode numbers 1..7
    ep_numbers = [e.episode_number for e in episodes]
    assert ep_numbers == [1, 2, 3, 4, 5, 6, 7]

    # Check that Episode 7 has finale conclusion
    ep7 = episodes[-1]
    assert ep7.is_finale or "Finale" in ep7.title or "Renewal" in ep7.title

    # Generate scenes for Episode 1
    scenes = story_svc.generate_scenes_for_episode(story.id, episodes[0].id)
    assert len(scenes) >= 10
    assert scenes[0].narration_text_ta is not None
    assert scenes[0].narration_text_en is not None
    assert scenes[0].camera_motion in ["zoom_in", "zoom_out", "pan_left", "pan_right", "static"]

    # Verify character layers created
    layers = db.query(SceneCharacterLayer).filter(
        SceneCharacterLayer.story_id == story.id,
        SceneCharacterLayer.scene_id == scenes[0].id
    ).all()
    assert len(layers) > 0


def test_image_adapter_local_mock(tmp_path):
    """Verifies LocalMockImageAdapter produces 1080x1920 styled background image."""
    adapter = LocalMockImageAdapter()
    out_file = tmp_path / "mock_bg.png"
    result = adapter.generate_scene_background(
        prompt="A neon cyberpunk temple at night in future Chennai",
        output_path=str(out_file),
        width=1080,
        height=1920,
    )
    assert Path(result["output_path"]).exists()
    assert result["width"] == 1080
    assert result["height"] == 1920
    assert result["degraded"] is True


def test_voice_adapter_piper_tamil(tmp_path):
    """Verifies offline Piper Tamil synthesis and media probing."""
    adapter = PiperVoiceAdapter()
    out_wav = tmp_path / "test_tamil.wav"
    result = adapter.synthesize_narration(
        text="வணக்கம், எம்.டி.ஆர்.எக்ஸ் அனிமேஷன் ஸ்டுடியோ உங்களை அன்புடன் வரவேற்கிறது.",
        language="ta",
        output_path=str(out_wav),
    )
    assert Path(result["output_path"]).exists()
    assert result["duration_seconds"] > 1.0
    assert result["channels"] in [1, 2]

    # Verify via media probe
    probe = probe_media(str(out_wav))
    assert probe["duration_seconds"] > 1.0
    assert probe["audio_codec"] in ["pcm_s16le", "pcm_f32le", "aac", "mp3"]


def test_layered_compositor(tmp_path):
    """Verifies that LayeredCompositor places character cutout onto 1080x1920 canvas."""
    compositor = LayeredCompositor(width=1080, height=1920)
    bg_path = tmp_path / "comp_bg.png"
    
    # Create background first
    mock_img = LocalMockImageAdapter()
    mock_img.generate_scene_background("Scenic sunset", str(bg_path), 1080, 1920)

    out_composite = tmp_path / "final_composite.png"
    layers = [
        {
            "cutout_path": None,  # Will trigger aesthetic silhouette fallback
            "character_name": "Kavya",
            "expression_name": "determined",
            "position_x": 540,
            "position_y": 1400,
            "scale": 1.0,
            "z_index": 1,
        }
    ]

    res = compositor.composite_scene(
        background_image_path=str(bg_path),
        character_layers=layers,
        output_path=str(out_composite),
    )
    assert Path(res["output_path"]).exists()
    assert res["width"] == 1080
    assert res["height"] == 1920
    assert res["layers_composited"] == 1


def test_ass_subtitle_generation(tmp_path):
    """Verifies ASS subtitle generation with Tamil text and vertical 9:16 margins."""
    generator = ASSSubtitleGenerator()
    out_ass = tmp_path / "tamil_test.ass"
    dialogues = [
        {"start_seconds": 0.0, "end_seconds": 3.5, "text": "மழை பெய்யத் தொடங்கியது."},
        {"start_seconds": 3.5, "end_seconds": 7.0, "text": "காவ்யா தனது பயணத்தைத் தொடர்ந்தாள்."},
    ]
    res_path = generator.generate_ass(dialogues, str(out_ass), language="ta")
    assert Path(res_path).exists()
    
    content = Path(res_path).read_text(encoding="utf-8")
    assert "PlayResX: 1080" in content
    assert "PlayResY: 1920" in content
    assert "மழை பெய்யத் தொடங்கியது" in content


def test_video_rendering_pipeline(tmp_path):
    """Verifies rendering a 1080x1920 9:16 vertical MP4 video with camera motion and ASS subtitles."""
    renderer = VideoRenderer()
    
    # Create 2 test background scenes
    bg1 = tmp_path / "scene_01.png"
    bg2 = tmp_path / "scene_02.png"
    img_gen = LocalMockImageAdapter()
    img_gen.generate_scene_background("Scene one morning", str(bg1), 1080, 1920)
    img_gen.generate_scene_background("Scene two evening", str(bg2), 1080, 1920)

    # Create short audio track
    audio_path = tmp_path / "narration.wav"
    voice_gen = PiperVoiceAdapter()
    voice_gen.synthesize_narration("முதல் காட்சி. இரண்டாம் காட்சி.", "ta", str(audio_path))

    # Create ASS subtitles
    sub_path = tmp_path / "subs.ass"
    sub_gen = ASSSubtitleGenerator()
    sub_gen.generate_ass([
        {"start_seconds": 0.0, "end_seconds": 2.5, "text": "முதல் காட்சி ஆரம்பம்"},
        {"start_seconds": 2.5, "end_seconds": 5.0, "text": "இரண்டாம் காட்சி தொடர்கிறது"},
    ], str(sub_path), language="ta")

    scene_inputs = [
        {"image_path": str(bg1), "duration_seconds": 2.5, "camera_motion": "zoom_in"},
        {"image_path": str(bg2), "duration_seconds": 2.5, "camera_motion": "pan_left"},
    ]

    out_mp4 = tmp_path / "rendered_output.mp4"
    res = renderer.render_episode(
        scene_renders=scene_inputs,
        audio_path=str(audio_path),
        subtitle_path=str(sub_path),
        output_video_path=str(out_mp4),
    )

    assert Path(res["file_path"]).exists()
    assert res["width"] == 1080
    assert res["height"] == 1920
    assert res["fps"] == 30
    assert res["duration_seconds"] >= 2.0
    assert res["file_hash"] is not None


def test_tamil_review_gate_and_approval_binding(db: Session):
    """Verifies that Tamil variants require explicit human review before asset generation and final approval."""
    story_svc = StoryService(db)
    story = story_svc.create_story_with_bible(
        title="Gate Test Story",
        description="Testing strict Tamil review and approval binding constraints.",
        genre="Drama",
        visual_style="Anime",
        primary_language="ta",
    )
    episodes = story_svc.generate_7_episode_arc(story.id)
    ep = episodes[0]

    # Find the Tamil variant
    var_ta = db.query(EpisodeVariant).filter(
        EpisodeVariant.episode_id == ep.id,
        EpisodeVariant.language == "ta"
    ).first()
    assert var_ta is not None
    assert var_ta.status == "tamil_review_pending"

    # Attempting to produce without approval MUST raise ReviewGateBlockedError
    pipeline_svc = PipelineService(db, image_adapter=LocalMockImageAdapter())
    with pytest.raises(ReviewGateBlockedError):
        pipeline_svc.produce_episode_variant(var_ta.id)

    db.refresh(var_ta)
    assert var_ta.status == "tamil_review_pending"

    # Now pass the Tamil review gate
    review_svc = ReviewService(db)
    review_res = review_svc.submit_review(
        variant_id=var_ta.id,
        stage="tamil_review",
        reviewer="Maran",
        decision="approved",
        notes="Authentic Thanjavur Tamil pronunciation verified.",
    )
    assert review_res["decision"] == "approved"

    # Refresh variant
    db.refresh(var_ta)
    assert var_ta.status == "generating_assets"

    # Produce the variant
    prod_res = pipeline_svc.produce_episode_variant(var_ta.id)
    assert prod_res["status"] == "success"

    db.refresh(var_ta)
    assert var_ta.status == "needs_review"

    # Render review gate: approve the final video
    render_approval = review_svc.submit_review(
        variant_id=var_ta.id,
        stage="render_review",
        reviewer="Maran",
        decision="approved",
        notes="Video and audio sync verified. Approved for queue.",
    )
    assert render_approval["decision"] == "approved"

    db.refresh(var_ta)
    assert var_ta.status == "approved"
    assert var_ta.approved_by == "Maran"
    assert var_ta.approval_render_hash == prod_res["file_hash"]


def test_image_replacement_invalidates_approval(db: Session):
    """Verifies that replacing a scene image resets approved variant to needs_review."""
    story_svc = StoryService(db)
    story = story_svc.create_story_with_bible(
        title="Invalidation Test",
        description="Verifying that asset replacement invalidates approval.",
        genre="Adventure",
        visual_style="Anime",
    )
    episodes = story_svc.generate_7_episode_arc(story.id)
    ep = episodes[0]
    scenes = story_svc.generate_scenes_for_episode(story.id, ep.id)

    var_en = db.query(EpisodeVariant).filter(
        EpisodeVariant.episode_id == ep.id,
        EpisodeVariant.language == "en"
    ).first()

    pipeline_svc = PipelineService(db, image_adapter=LocalMockImageAdapter())
    review_svc = ReviewService(db)

    # Produce and approve
    prod = pipeline_svc.produce_episode_variant(var_en.id)
    review_svc.submit_review(
        variant_id=var_en.id,
        stage="render_review",
        reviewer="Reviewer1",
        decision="approved"
    )
    db.refresh(var_en)
    assert var_en.status == "approved"
    assert var_en.approval_render_hash is not None

    # 1. Replace scene image -> must invalidate approval
    pipeline_svc.replace_scene_image(scenes[0].id, "C:/mtrx-studio/storage/new_bg.png")

    db.refresh(var_en)
    assert var_en.status == "needs_review"
    assert var_en.approved_by is None
    assert var_en.approval_render_hash is None

    # Re-approve
    review_svc.submit_review(variant_id=var_en.id, stage="render_review", reviewer="Reviewer1", decision="approved")
    db.refresh(var_en)
    assert var_en.status == "approved"

    # 2. Update scene script -> must invalidate approval
    pipeline_svc.update_scene_script(scenes[0].id, narration_text_en="New updated narration text.")
    db.refresh(var_en)
    assert var_en.status == "needs_review"
    assert var_en.approved_by is None
    assert var_en.approval_render_hash is None

    # Re-approve
    review_svc.submit_review(variant_id=var_en.id, stage="render_review", reviewer="Reviewer1", decision="approved")
    db.refresh(var_en)
    assert var_en.status == "approved"

    # 3. Update character layer -> must invalidate approval
    layers = db.query(SceneCharacterLayer).filter(SceneCharacterLayer.scene_id == scenes[0].id).all()
    if layers:
        pipeline_svc.update_scene_layer(layers[0].id, scale=1.2)
        db.refresh(var_en)
        assert var_en.status == "needs_review"
        assert var_en.approved_by is None
        assert var_en.approval_render_hash is None
