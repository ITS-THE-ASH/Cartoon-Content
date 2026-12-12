import tempfile
from pathlib import Path
from app.scene_renderer import make_background, render_frame, W, H
from app.story_generator import generate_story

def test_local_story_fallback_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("DEMO_MODE", "false")
    settings = {"scenes": 6, "recurring_characters": []}
    story = generate_story(settings, "unit-test-episode")
    assert len(story["scenes"]) == 6
    assert story["generation"] == "local-fallback"
    assert all(scene.get("world") for scene in story["scenes"])

def test_demo_mode_does_not_call_gemini(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("GEMINI_API_KEY", "not-a-real-key")
    story = generate_story({"scenes": 6, "recurring_characters": []}, "demo-episode")
    assert story["generation"] == "local-fallback"

def test_renderer_creates_frame():
    story = {"title": "A Test Adventure"}
    scene = {"world": "forest", "narration": "The friends find a glowing leaf.",
             "prop": "star", "mood": "curious", "action": "discover"}
    background = make_background(scene, 0, story)
    frame = render_frame(background, scene, 0, story, 0, 12)
    assert frame.size == (W, H)
    with tempfile.TemporaryDirectory() as temp:
        target = Path(temp) / "frame.png"
        frame.save(target)
        assert target.exists() and target.stat().st_size > 1000
