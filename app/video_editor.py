"""Create a vertical cartoon short from animated scenes and generated narration."""
from pathlib import Path
import json
import subprocess
from .animation_engine import make_clip, concatenate
from .voice_engine import make_voice, make_music, mix_audio

def render_video(story: dict, out_dir: str, duration_seconds: int = 30, fps: int = 24):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    scenes = story["scenes"]
    per_scene = max(4, duration_seconds // len(scenes))
    clips = []
    for i, scene in enumerate(scenes):
        clip_path = f"{out_dir}/scene_{i:02d}.mp4"
        make_clip(scene, i, story, clip_path, per_scene, fps=fps, render_fps=12)
        clips.append(clip_path)
    silent_path = f"{out_dir}/silent.mp4"
    concatenate(clips, silent_path)
    duration = per_scene * len(scenes)
    narration = " ".join(" ".join(x for x in (s.get("narration", ""), s.get("dialogue", "")) if x) for s in scenes)
    voice_path = f"{out_dir}/voice.wav"
    has_voice = make_voice(narration, voice_path)
    music_path = f"{out_dir}/music.wav"
    make_music(music_path, duration)
    final_path = f"{out_dir}/video.mp4"
    mix_audio(silent_path, voice_path if has_voice else None, music_path, final_path, duration)
    probe = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_name,width,height",
        "-of", "json", final_path
    ], check=True, capture_output=True, text=True)
    details = json.loads(probe.stdout)
    stream = next((s for s in details.get("streams", []) if s.get("codec_name") == "h264"), None)
    if not stream or stream.get("width") != 720 or stream.get("height") != 1280:
        raise RuntimeError("Rendered file failed vertical H.264 validation")
    return final_path
