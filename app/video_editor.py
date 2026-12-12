"""Render six scene illustrations, animate, and add narration plus original music."""
from pathlib import Path
from .animation_engine import make_clip, concatenate
from .voice_engine import make_voice, make_music, mix_audio
from .scene_renderer import render_scene

def render_video(story: dict, out_dir: str, duration_seconds: int, fps: int):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    scenes = story["scenes"]
    per_scene = max(3, duration_seconds // len(scenes))
    clips = []
    for i, scene in enumerate(scenes):
        image_path = f"{out_dir}/scene_{i:02d}.png"
        clip_path = f"{out_dir}/clip_{i:02d}.mp4"
        render_scene(scene, i, story, image_path)
        make_clip(image_path, clip_path, per_scene, fps)
        clips.append(clip_path)
    silent_path = f"{out_dir}/silent.mp4"
    concatenate(clips, silent_path)

    duration = per_scene * len(scenes)
    narration = " ".join(scene.get("narration", "") for scene in scenes)
    voice_path = f"{out_dir}/voice.wav"
    has_voice = make_voice(narration, voice_path)
    music_path = f"{out_dir}/music.wav"
    make_music(music_path, duration)
    final_path = f"{out_dir}/video.mp4"
    mix_audio(silent_path, voice_path if has_voice else None, music_path, final_path, duration)
    return final_path
