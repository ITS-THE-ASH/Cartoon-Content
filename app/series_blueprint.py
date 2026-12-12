"""Load and validate a structured Leo & Rio episode blueprint."""
from __future__ import annotations

import json
from pathlib import Path

REQUIRED_SCENE_FIELDS = (
    "number", "duration_seconds", "location", "camera", "action",
    "required_visual_elements", "narration", "leo_dialogue", "rio_audio",
)


def load_episode(path: str | Path) -> dict:
    episode_path = Path(path)
    data = json.loads(episode_path.read_text(encoding="utf-8"))
    validate_episode(data)
    return data


def validate_episode(data: dict) -> None:
    if not isinstance(data, dict):
        raise ValueError("Episode blueprint must be a JSON object")
    if not data.get("title") or not data.get("series"):
        raise ValueError("Episode must include a series name and title")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Episode must contain at least one scene")

    seen_numbers = set()
    for scene in scenes:
        missing = [field for field in REQUIRED_SCENE_FIELDS if field not in scene]
        if missing:
            raise ValueError(f"Scene is missing required fields: {', '.join(missing)}")
        number = scene["number"]
        if number in seen_numbers:
            raise ValueError(f"Duplicate scene number: {number}")
        seen_numbers.add(number)
        if not isinstance(scene["required_visual_elements"], list) or not scene["required_visual_elements"]:
            raise ValueError(f"Scene {number} has no required visual elements")
        if not scene["action"].strip() or not scene["camera"].strip():
            raise ValueError(f"Scene {number} needs a specific action and camera plan")
        for element in scene["required_visual_elements"]:
            if not isinstance(element, str) or not element.strip():
                raise ValueError(f"Scene {number} contains an empty visual requirement")

    if seen_numbers != set(range(1, len(scenes) + 1)):
        raise ValueError("Scene numbers must be consecutive, starting at 1")
    if data.get("publishing", {}).get("status") != "disabled_pending_visual_approval":
        raise ValueError("Publishing must remain disabled until visual approval")
