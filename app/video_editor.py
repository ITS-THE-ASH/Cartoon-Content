"""Create a vertical short with paced neural narration and scene-matched animation."""
from pathlib import Path
import json
import math
import subprocess

from .animation_engine import make_clip, concatenate
from .voice_engine import make_episode_voice, make_music, mix_audio


def render_video(story: dict, out_dir: str, duration_seconds: int = 48, fps: int = 24):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    scenes = story["scenes"]
    target_scene_seconds = max(8, math.ceil(duration_seconds / max(1, len(scenes))))

    # Generate speech first. Each scene is held long enough for its narration/dialogue.
    voice_path = f"{out_dir}/voice.wav"
    scene_durations = make_episode_voice(story, voice_path, target_scene_seconds)
    clips = []
    for i, scene in enumerate(scenes):
        clip_path = f"{out_dir}/scene_{i:02d}.mp4"
        make_clip(scene, i, story, clip_path, scene_durations[i],
                  fps=fps, render_fps=12)
        clips.append(clip_path)

    silent_path = f"{out_dir}/silent.mp4"
    concatenate(clips, silent_path)
    duration = sum(scene_durations)
    music_path = f"{out_dir}/music.wav"
    make_music(music_path, duration)
    final_path = f"{out_dir}/video.mp4"
    mix_audio(silent_path, voice_path, music_path, final_path, duration)

    probe = subprocess.run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=codec_name,width,height",
        "-of", "json", final_path
    ], check=True, capture_output=True, text=True)
    details = json.loads(probe.stdout)
    stream = next((s for s in details.get("streams", []) if s.get("codec_name") == "h264"), None)
    if not stream or stream.get("width") != 720 or stream.get("height") != 1280:
        raise RuntimeError("Rendered file failed vertical H.264 validation")
    if not any(s.get("codec_name") == "aac" for s in details.get("streams", [])):
        raise RuntimeError("Rendered file is missing AAC audio")
    return final_path
