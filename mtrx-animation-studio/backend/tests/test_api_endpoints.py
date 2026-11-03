"""
MTRX Animation Studio - API Integration Test
Tests health, stories, characters, episodes, batches, and spikes endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["studio"] == "MTRX Animation Studio"

def test_spikes_status():
    res = client.get("/api/spikes/status")
    assert res.status_code == 200
    data = res.json()
    assert data["ffmpeg"]["installed"] is True
    assert data["character_cutouts"]["status"] == "verified"
    assert data["tamil_voice"]["status"] == "verified"

def test_create_and_list_story():
    payload = {
        "title": "Chola Chronicles",
        "description": "Historical sci-fi set in 11th century Thanjavur",
        "genre": "Historical Sci-Fi",
        "visual_style": "Cel-Shaded Anime",
        "primary_language": "ta",
        "target_episodes": 7,
        "bible": {
            "world_rules": "Steam-powered bronze automatons coexist with Chola temple architecture.",
            "forbidden_tropes": "No European medieval fantasy armor.",
            "visual_style_guide": "Warm ochre, deep crimson, and bronze accents with high-contrast inks."
        }
    }
    res = client.post("/api/stories", json=payload)
    assert res.status_code == 201
    story = res.json()
    assert story["title"] == "Chola Chronicles"
    assert len(story["bibles"]) == 1
    assert story["bibles"][0]["version"] == 1

    # List stories
    list_res = client.get("/api/stories")
    assert list_res.status_code == 200
    assert any(s["id"] == story["id"] for s in list_res.json())

    # Create character in story
    char_payload = {
        "story_id": story["id"],
        "name": "Kavya",
        "role": "protagonist",
        "personality": "Inventive and fiercely independent",
        "appearance_dna": "Bronze skin, dark braided hair with gold beads, sharp gaze",
        "clothing_dna": "Traditional silk dhoti trousers with leather tool harness",
        "voice_profile": "ta-IN-PallaviNeural"
    }
    char_res = client.post("/api/characters", json=char_payload)
    assert char_res.status_code == 201
    char = char_res.json()
    assert char["name"] == "Kavya"
    assert char["story_id"] == story["id"]

    # Create episode 1
    ep_payload = {
        "story_id": story["id"],
        "episode_number": 1,
        "title": "The Bronze Automaton",
        "summary": "Kavya discovers an ancient automaton beneath the Brihadisvara temple."
    }
    ep_res = client.post("/api/episodes", json=ep_payload)
    assert ep_res.status_code == 201
    ep = ep_res.json()
    assert ep["episode_number"] == 1
    assert len(ep["variants"]) == 2  # Tamil and English variants created automatically!
    assert any(v["language"] == "ta" for v in ep["variants"])
    assert any(v["language"] == "en" for v in ep["variants"])
