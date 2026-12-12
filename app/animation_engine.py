"""Render frame-by-frame character movement and encode each shot with FFmpeg."""
import subprocess
from .scene_renderer import make_background, render_frame, W, H

def make_clip(scene: dict, index: int, story: dict, output_path: str,
              duration: int, fps: int = 24, render_fps: int = 12):
    background = make_background(scene, index, story)
    frame_count = max(1, int(duration * render_fps))
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(render_fps), "-i", "pipe:0",
        "-vf", f"fps={fps}", "-an", "-c:v", "libx264", "-preset", "ultrafast",
        "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", output_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        assert proc.stdin is not None
        for frame_no in range(frame_count):
            frame = render_frame(background, scene, index, story, frame_no, frame_count)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read() if proc.stderr else b""
        code = proc.wait()
        if code:
            raise RuntimeError(f"FFmpeg failed for scene {index}: {stderr.decode(errors='replace')[-2000:]}")
    except Exception:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        raise

def concatenate(clips: list[str], output_path: str):
    manifest_path = output_path + ".concat.txt"
    with open(manifest_path, "w", encoding="utf-8") as manifest:
        for clip in clips:
            escaped = str(__import__("pathlib").Path(clip).resolve()).replace("'", "'\\''")
            manifest.write(f"file '{escaped}'\n")
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
        "-safe", "0", "-i", manifest_path, "-c:v", "libx264", "-preset", "ultrafast",
        "-crf", "23", "-pix_fmt", "yuv420p", "-r", "24", "-movflags", "+faststart", output_path,
    ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
