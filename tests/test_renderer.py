import tempfile
from pathlib import Path
from app.scene_renderer import render_scene

def test_scene_renderer_creates_png():
    story = {
        "title": "Test Adventure",
        "scenes": [],
    }
    scene = {
        "visual": "Two friends explore a garden.",
        "narration": "They discover a tiny flower."
    }
    with tempfile.TemporaryDirectory() as temp:
        path = str(Path(temp) / "scene.png")
        render_scene(scene, 0, story, path)
        assert Path(path).exists()
        assert Path(path).stat().st_size > 1000
