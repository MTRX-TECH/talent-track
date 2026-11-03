"""
MTRX Animation Studio - Story Service
Orchestrates story creation, versioned Bible management, 7-episode arc generation,
scene breakdown, character layering, and bilingual episode variants.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models import (
    Story, StoryBible, Episode, EpisodeVariant, Scene, SceneCharacterLayer,
    PlotThread, ContinuityLedger, Character, CharacterExpression, ReviewLog
)
from app.engines.story import get_story_adapter


class StoryService:
    def __init__(self, db: Session):
        self.db = db
        self.adapter = get_story_adapter()

    def create_story_with_bible(
        self,
        title: str,
        description: str,
        genre: str,
        visual_style: str,
        primary_language: str = "ta",
        weekly_batch_id: Optional[str] = None,
    ) -> Story:
        """Creates a new story and generates version 1 of its Story Bible."""
        story = Story(
            title=title,
            description=description,
            genre=genre,
            visual_style=visual_style,
            primary_language=primary_language,
            weekly_batch_id=weekly_batch_id,
            status="active",
        )
        self.db.add(story)
        self.db.flush()

        # Generate Story Bible via adapter
        bible_data = self.adapter.generate_story_bible(
            story_title=title,
            story_concept=description,
            genre=genre,
            visual_style=visual_style,
        )

        bible = StoryBible(
            story_id=story.id,
            version=1,
            world_rules=bible_data["world_rules"],
            forbidden_tropes=bible_data["forbidden_tropes"],
            visual_style_guide=bible_data["visual_style_guide"],
            is_locked=False,
        )
        self.db.add(bible)
        self.db.commit()
        self.db.refresh(story)
        return story

    def generate_7_episode_arc(self, story_id: str) -> List[Episode]:
        """Generates 7 interconnected episodes, opens plot threads, and creates bilingual variants."""
        story = self.db.query(Story).filter(Story.id == story_id).first()
        if not story:
            raise ValueError(f"Story {story_id} not found")

        bible = self.db.query(StoryBible).filter(
            StoryBible.story_id == story_id
        ).order_by(StoryBible.version.desc()).first()

        characters = self.db.query(Character).filter(Character.story_id == story_id).all()
        char_list = [{"id": c.id, "name": c.name, "role": c.role} for c in characters]

        bible_dict = {
            "world_rules": bible.world_rules if bible else "Standard narrative rules",
            "forbidden_tropes": bible.forbidden_tropes if bible else "",
            "visual_style_guide": bible.visual_style_guide if bible else story.visual_style,
        }

        arc = self.adapter.generate_episode_arc(
            story_id=story.id,
            story_title=story.title,
            story_description=story.description,
            genre=story.genre,
            bible=bible_dict,
            characters=char_list,
            num_episodes=7,
        )

        episodes = []
        threads_to_add = []

        for ep_data in arc:
            ep_num = ep_data["episode_number"]
            # Check if episode already exists
            existing_ep = self.db.query(Episode).filter(
                Episode.story_id == story.id,
                Episode.episode_number == ep_num
            ).first()

            if not existing_ep:
                episode = Episode(
                    story_id=story.id,
                    episode_number=ep_num,
                    title=ep_data["title"],
                    summary=ep_data.get("synopsis", ep_data.get("summary", "")),
                    is_finale=(ep_num == 7),
                )
                self.db.add(episode)
                self.db.flush()
            else:
                episode = existing_ep

            # Create or ensure bilingual variants (Tamil and English)
            for lang in ["ta", "en"]:
                existing_var = self.db.query(EpisodeVariant).filter(
                    EpisodeVariant.episode_id == episode.id,
                    EpisodeVariant.language == lang
                ).first()
                if not existing_var:
                    init_status = "tamil_review_pending" if lang == "ta" else "draft"
                    variant = EpisodeVariant(
                        episode_id=episode.id,
                        language=lang,
                        status=init_status,
                    )
                    self.db.add(variant)

            # Record plot threads
            for thread_title in ep_data.get("plot_threads_opened", []):
                thread = PlotThread(
                    story_id=story.id,
                    title=thread_title,
                    description=f"Thread opened in Ep {ep_num}: {thread_title}",
                    opened_in_episode_id=episode.id,
                    status="open",
                )
                threads_to_add.append(thread)

            # Mark resolved threads if present
            for resolved_title in ep_data.get("plot_threads_resolved", []):
                for open_thread in threads_to_add:
                    if open_thread.title == resolved_title:
                        open_thread.status = "resolved"
                        open_thread.resolved_in_episode_id = episode.id
                        open_thread.resolved_at = datetime.utcnow()

            episodes.append(episode)

        for th in threads_to_add:
            self.db.add(th)

        self.db.commit()
        return episodes

    def generate_scenes_for_episode(
        self,
        story_id: str,
        episode_id: str,
    ) -> List[Scene]:
        """Generates scenes and character compositing layers for an episode."""
        episode = self.db.query(Episode).filter(
            Episode.story_id == story_id,
            Episode.id == episode_id
        ).first()
        if not episode:
            raise ValueError(f"Episode {episode_id} not found in story {story_id}")

        story = self.db.query(Story).filter(Story.id == story_id).first()
        characters = self.db.query(Character).filter(Character.story_id == story_id).all()
        
        # If no characters exist for this story, create a default protagonist with expressions
        if not characters:
            protagonist = Character(
                story_id=story_id,
                name="Hero",
                role="protagonist",
                personality="Courageous and perceptive",
                appearance_dna="Dark hair, expressive eyes, athletic anime silhouette",
                clothing_dna="Adventurer vest with utility belts and traditional accents",
                voice_profile="neutral_medium",
            )
            self.db.add(protagonist)
            self.db.flush()
            
            for expr in ["neutral", "happy", "angry", "sad", "surprised", "talking"]:
                self.db.add(CharacterExpression(
                    character_id=protagonist.id,
                    expression_name=expr,
                    png_file_path=f"storage/characters/{protagonist.id}/expressions/{expr}.png",
                    asset_hash="placeholder_hash",
                ))
            self.db.flush()
            characters = [protagonist]

        char_list = [{"id": c.id, "name": c.name} for c in characters]

        # Call adapter
        scene_dicts = self.adapter.generate_episode_scenes(
            story_id=story_id,
            episode_id=episode_id,
            episode_number=episode.episode_number,
            episode_title=episode.title,
            synopsis=episode.summary,
            characters=char_list,
            visual_style=story.visual_style,
            target_duration_seconds=120,
        )

        created_scenes = []
        for s_data in scene_dicts:
            existing_scene = self.db.query(Scene).filter(
                Scene.story_id == story_id,
                Scene.episode_id == episode_id,
                Scene.scene_number == s_data["scene_number"]
            ).first()

            if existing_scene:
                scene = existing_scene
                scene.narration_text_en = s_data["narration_text_en"]
                scene.narration_text_ta = s_data["narration_text_ta"]
                scene.background_prompt = s_data["background_prompt"]
                scene.camera_motion = s_data["camera_motion"]
                scene.duration_seconds = s_data["duration_seconds"]
                scene.degraded = s_data.get("degraded", False)
                scene.degraded_reason = s_data.get("degraded_reason")
            else:
                scene = Scene(
                    story_id=story_id,
                    episode_id=episode_id,
                    scene_number=s_data["scene_number"],
                    narration_text_en=s_data["narration_text_en"],
                    narration_text_ta=s_data["narration_text_ta"],
                    background_prompt=s_data["background_prompt"],
                    camera_motion=s_data["camera_motion"],
                    duration_seconds=s_data["duration_seconds"],
                    degraded=s_data.get("degraded", False),
                    degraded_reason=s_data.get("degraded_reason"),
                )
                self.db.add(scene)
                self.db.flush()

            # Clear any old layers and add new layers
            self.db.query(SceneCharacterLayer).filter(
                SceneCharacterLayer.story_id == story_id,
                SceneCharacterLayer.scene_id == scene.id
            ).delete()

            for layer in s_data.get("character_layers", []):
                # Ensure expression exists in character_expressions
                expr_record = self.db.query(CharacterExpression).filter(
                    CharacterExpression.character_id == layer["character_id"],
                    CharacterExpression.expression_name == layer["expression_name"]
                ).first()
                if not expr_record:
                    # Create default expression record
                    expr_record = CharacterExpression(
                        character_id=layer["character_id"],
                        expression_name=layer["expression_name"],
                        png_file_path=f"storage/characters/{layer['character_id']}/expressions/{layer['expression_name']}.png",
                        asset_hash="placeholder_hash",
                    )
                    self.db.add(expr_record)
                    self.db.flush()

                char_layer = SceneCharacterLayer(
                    story_id=story_id,
                    scene_id=scene.id,
                    character_id=layer["character_id"],
                    expression_name=layer["expression_name"],
                    position_x=layer.get("position_x", 540),
                    position_y=layer.get("position_y", 1200),
                    scale=layer.get("scale", 1.0),
                    z_index=layer.get("z_index", 1),
                )
                self.db.add(char_layer)

            created_scenes.append(scene)

        self.db.commit()
        return created_scenes
