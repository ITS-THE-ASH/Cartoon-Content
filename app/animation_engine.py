"""Create gentle camera motion from still illustrations using FFmpeg."""
import subprocess
from pathlib import Path

def make_clip(image_path: str, output_path: str, duration: int, fps: int = 24):
    frames = duration * fps
    vf = (
        "scale=900:1600:force_original_aspect_ratio=increase,"
        "crop=900:1600,"
        f"zoompan=z='min(zoom+0.0007,1.07)':"
        "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s=720x1280:fps={fps},format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", image_path,
        "-vf", vf, "-t", str(duration), "-r", str(fps),
        "-an", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "25", "-movflags", "+faststart", output_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def concatenate(clips, output_path):
    manifest = Path(output_path).with_suffix(".txt")
    manifest.write_text("".join(f"file '{Path(p).resolve()}'\n" for p in clips))
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(manifest), "-c", "copy", "-movflags", "+faststart", output_path
    ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
