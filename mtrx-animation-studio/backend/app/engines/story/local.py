"""
MTRX Animation Studio - Local Story Adapter (Offline & Deterministic Fallback)
Provides structured, rich 7-episode narrative arcs and scene breakdowns with English and Tamil narration.
Marks degraded=True with clear reasoning.
"""

from typing import Dict, Any, List, Optional
from app.engines.story.base import BaseStoryAdapter


class LocalStoryAdapter(BaseStoryAdapter):
    """Offline deterministic story generator for tests, offline operation, and quota fallbacks."""

    def __init__(self):
        self.name = "local_template"

    def generate_story_bible(
        self,
        story_title: str,
        story_concept: str,
        genre: str,
        visual_style: str,
        target_audience: str = "general",
    ) -> Dict[str, Any]:
        return {
            "world_rules": (
                f"Setting: In a world shaped by {genre.lower()} aesthetics and {visual_style.lower()} visuals. "
                "1. All actions have consequences visible in subsequent episodes. "
                "2. Technology/magic follows clear constraints established in Episode 1. "
                "3. Character choices drive the plot forward rather than random coincidence."
            ),
            "forbidden_tropes": (
                "No deus-ex-machina endings; No reset of canon at the end of episodes; "
                "No sudden character personality reversals without established triggers."
            ),
            "visual_style_guide": (
                f"Visual Style: {visual_style}. 9:16 vertical framing, dynamic compositions with rule-of-thirds, "
                "bold silhouettes, expressive facial close-ups, saturated lighting suited for mobile viewing."
            ),
            "character_archetypes": [
                {"role": "protagonist", "expression_range": ["neutral", "happy", "determined", "surprised"]},
                {"role": "ally_or_mentor", "expression_range": ["neutral", "wise", "serious"]},
                {"role": "antagonist_or_obstacle", "expression_range": ["smug", "angry", "shocked"]},
            ],
            "degraded": True,
            "degraded_reason": "Local deterministic story template engine used (offline fallback)",
        }

    def generate_episode_arc(
        self,
        story_id: str,
        story_title: str,
        story_description: str,
        genre: str,
        bible: Dict[str, Any],
        characters: List[Dict[str, Any]],
        num_episodes: int = 7,
    ) -> List[Dict[str, Any]]:
        char_names = [c.get("name", "Hero") for c in characters] if characters else ["Kavya", "Arjun"]
        p1 = char_names[0]
        p2 = char_names[1] if len(char_names) > 1 else "Arjun"

        # 7-episode arc with classical three-act progression and complete resolution
        templates = [
            {
                "episode_number": 1,
                "title": f"The Awakening of {p1}",
                "synopsis": f"{p1} discovers an unexpected mystery that changes their daily life forever. An ancient artifact stirs.",
                "premise": f"Life was peaceful until {p1} uncovered a hidden secret in the heart of the district.",
                "conflict": f"{p1} and {p2} must decide whether to investigate or ignore the omen.",
                "climax": f"A sudden pulse of energy locks the district gates, cutting off escape.",
                "resolution_or_cliffhanger": "A cryptic symbol appears glowing on the ground. To be continued...",
                "plot_threads_opened": ["The Secret of the Ancient Artifact", f"{p1}'s Hidden Lineage"],
                "plot_threads_resolved": [],
            },
            {
                "episode_number": 2,
                "title": "Crossing the Threshold",
                "synopsis": f"{p1} and {p2} venture into uncharted territory to uncover the truth behind the seal.",
                "premise": "The seal is weakening and time is running short.",
                "conflict": "Environmental hazards and mechanical sentinels block the primary path.",
                "climax": f"{p2} risks everything to trigger a bypass switch while {p1} holds the line.",
                "resolution_or_cliffhanger": "They make it through, but an ominous shadow is tracking them.",
                "plot_threads_opened": ["The Shadow Pursuer"],
                "plot_threads_resolved": [],
            },
            {
                "episode_number": 3,
                "title": "Shadows and Whispers",
                "synopsis": f"The mysterious pursuer reveals clues about why {p1} was chosen.",
                "premise": "Separated in a labyrinth, both characters must rely on quick wits.",
                "conflict": "Illusionary echoes tempt them with false memories.",
                "climax": f"{p1} sees through the illusion and shatters the crystal core.",
                "resolution_or_cliffhanger": f"{p1} finds out {p2} was keeping a secret about their past.",
                "plot_threads_opened": [f"{p2}'s Hidden Promise"],
                "plot_threads_resolved": [],
            },
            {
                "episode_number": 4,
                "title": "The Broken Pact",
                "synopsis": f"Tension flares between {p1} and {p2} as truths come out, but a greater peril approaches.",
                "premise": "Trust is tested at the midpoint of their journey.",
                "conflict": "Disagreements threaten to tear the alliance apart before the storm hits.",
                "climax": "The rival faction strikes directly at their base camp.",
                "resolution_or_cliffhanger": f"{p2} sacrifices their safety to save {p1} from capture.",
                "plot_threads_opened": ["The Rival Faction's Masterplan"],
                "plot_threads_resolved": [f"{p2}'s Hidden Promise"],
            },
            {
                "episode_number": 5,
                "title": "Into the Lion's Den",
                "synopsis": f"{p1} launches a daring solo rescue mission to retrieve {p2} from the citadel.",
                "premise": "All odds are against {p1}, but determination yields a breakthrough.",
                "conflict": "Infiltrating heavily fortified defences without triggering alerts.",
                "climax": f"{p1} outsmarts the guardian sentry and frees {p2}.",
                "resolution_or_cliffhanger": "The citadel alarm sounds, triggering the countdown to final activation.",
                "plot_threads_opened": ["The Citadel Countdown"],
                "plot_threads_resolved": ["The Shadow Pursuer"],
            },
            {
                "episode_number": 6,
                "title": "The Gathering Storm",
                "synopsis": f"United once more, {p1} and {p2} assemble the final components needed to stop the cataclysm.",
                "premise": "The penultimate hour: everything hinges on synchronization.",
                "conflict": "The rival commander unleashes the full might of their war machine.",
                "climax": f"{p1} and {p2} execute a synchronized strike, penetrating the inner sanctum.",
                "resolution_or_cliffhanger": "The inner core begins overloading. The ultimate test of will begins!",
                "plot_threads_opened": [],
                "plot_threads_resolved": ["The Citadel Countdown"],
            },
            {
                "episode_number": 7,
                "title": "Dawn of Renewal (Series Finale)",
                "synopsis": f"In a decisive confrontation, {p1} seals the ancient breach, restoring harmony forever.",
                "premise": "The final battle where all sacrifices find their true meaning.",
                "conflict": "The central power core threatens total collapse unless stabilized directly.",
                "climax": f"{p1} channels the artifact's true harmonic resonance, neutralizing the threat.",
                "resolution_or_cliffhanger": "Peace returns to the city. The sun rises on a new era of courage. The end.",
                "plot_threads_opened": [],
                "plot_threads_resolved": [
                    "The Secret of the Ancient Artifact",
                    f"{p1}'s Hidden Lineage",
                    "The Rival Faction's Masterplan",
                ],
            },
        ]
        return templates[:num_episodes]

    def generate_episode_scenes(
        self,
        story_id: str,
        episode_id: str,
        episode_number: int,
        episode_title: str,
        synopsis: str,
        characters: List[Dict[str, Any]],
        visual_style: str,
        target_duration_seconds: int = 120,
    ) -> List[Dict[str, Any]]:
        # Generates ~12 scenes (~10s each = 120s total)
        char1 = characters[0] if characters else {"id": "char1", "name": "Kavya"}
        char2 = characters[1] if len(characters) > 1 else {"id": "char2", "name": "Arjun"}

        camera_cycle = ["zoom_in", "pan_left", "zoom_out", "pan_right", "static"]
        scenes = []

        tamil_narration_templates = [
            f"அமைதியான அதிகாலைப் பொழுதில், {char1.get('name', 'நாயகன்')} தன் பயணத்தைத் தொடங்குகிறான்.",
            "காற்றில் ஒரு புதிய மர்மத்தின் அதிர்வு கலந்திருந்தது.",
            "பழைய கோட்டையின் சுவர்களில் மறைக்கப்பட்ட ரகசியங்கள் ஒளிரத் தொடங்கின.",
            f"{char1.get('name', 'நாயகன்')} சற்றும் எதிர்பாராத விசித்திரமான ஒரு ஒலியை கேட்டான்.",
            f"அப்போது {char2.get('name', 'நண்பன்')} வேகமாக அங்கு வந்து எச்சரித்தான்.",
            "இருவரும் சேர்ந்து ஆபத்தான பாதையை கடக்க வேண்டிய தருணம் இது.",
            "கண் இமைக்கும் நேரத்தில் சுவர்கள் அதிரத் தொடங்கின.",
            "துணிச்சலுடன் அவர்கள் முன்னோக்கி ஓடினர்.",
            "எதிர்பாராத திருப்பமாக ஒரு புதிய பாதை உருவானது.",
            f"இறுதியாக {char1.get('name', 'நாயகன்')} அந்த விடையைக் கண்டறிந்தான்.",
            "ஆனால் இந்த வெற்றிக்குப் பின்னால் மற்றொரு மர்மம் காத்திருக்கிறது.",
            "அடுத்த சாகசம் எங்கே தொடங்கும்? காலம் தான் பதில் சொல்ல வேண்டும்.",
        ]

        english_narration_templates = [
            f"In the calm silence of dawn, {char1.get('name', 'our hero')} prepared for what lay ahead.",
            "A sudden whisper carried upon the wind signaled a shift in fate.",
            "The ancient symbols etched into the wall began to pulse with vibrant light.",
            f"{char1.get('name', 'Our hero')} halted, noticing a subtle irregularity in the foundation.",
            f"Suddenly, {char2.get('name', 'the partner')} arrived with urgent news.",
            "There was no turning back now; the bridge had begun to collapse.",
            "Together, they braced for the shockwave tearing across the chamber.",
            "With calm focus and swift reflexes, they leaped across the abyss.",
            "The mechanism yielded, revealing the chamber's long-lost secret.",
            f"At last, {char1.get('name', 'our hero')} secured the critical talisman.",
            "The immediate danger subsided, but the greater journey was just unfolding.",
            "Peace returned momentarily, setting the stage for tomorrow's challenge.",
        ]

        expressions = ["neutral", "happy", "talking", "surprised", "angry", "sad"]

        for i in range(12):
            scene_num = i + 1
            cam = camera_cycle[i % len(camera_cycle)]
            expr = expressions[i % len(expressions)]

            # Character layers (compositing position)
            layers = [
                {
                    "character_id": char1["id"],
                    "expression_name": expr,
                    "position_x": 540,
                    "position_y": 1200,
                    "scale": 1.0,
                    "z_index": 1,
                }
            ]

            scene_dict = {
                "scene_number": scene_num,
                "duration_seconds": 10.0,
                "narration_text_en": english_narration_templates[i],
                "narration_text_ta": tamil_narration_templates[i],
                "background_prompt": (
                    f"A cinematic vertical anime scene, {visual_style} art style, "
                    f"scene {scene_num} of {episode_title}, dramatic lighting, 9:16 aspect ratio, masterpiece, detailed environment"
                ),
                "camera_motion": cam,
                "character_layers": layers,
                "canon_state_changes": [f"Scene {scene_num}: {char1.get('name', 'Hero')} reached waypoint {scene_num}."],
                "degraded": True,
                "degraded_reason": "Generated with Local deterministic story template",
            }
            scenes.append(scene_dict)

        return scenes
