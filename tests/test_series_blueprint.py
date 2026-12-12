import json
from pathlib import Path

from app.series_blueprint import load_episode


def test_leo_rio_pilot_blueprint_is_complete():
    path = Path("series/leo_rio/episodes/001_the_little_red_kite.json")
    episode = load_episode(path)
    assert episode["series"] == "Leo & Rio's Adventures"
    assert len(episode["scenes"]) == 6
    assert sum(scene["duration_seconds"] for scene in episode["scenes"]) == 45
    for scene in episode["scenes"]:
        elements = " ".join(scene["required_visual_elements"]).lower()
        assert "leo" in elements
        assert "rio" in elements
        assert scene["narration"].strip()
        assert scene["camera"].strip()


def test_episode_blueprint_rejects_missing_visual_requirements(tmp_path):
    from app.series_blueprint import validate_episode

    bad = {
        "series": "Leo & Rio's Adventures",
        "title": "Broken scene",
        "scenes": [{"number": 1, "duration_seconds": 4}],
        "publishing": {"status": "disabled_pending_visual_approval"}
    }
    try:
        validate_episode(bad)
    except ValueError as exc:
        assert "missing required fields" in str(exc)
    else:
        raise AssertionError("Invalid episode blueprint was accepted")
