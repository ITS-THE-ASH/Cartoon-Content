"""Optional narration and an original generated backing-music bed."""
import math
import shutil
import subprocess
import wave
import numpy as np

def make_voice(text: str, output_path: str) -> bool:
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        return False
    subprocess.run([exe, "-v", "en", "-s", "150", "-w", output_path, text],
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return True

def make_music(output_path: str, duration: int, sample_rate: int = 22050):
    # A simple original, quiet instrumental motif synthesized from sine waves.
    count = duration * sample_rate
    audio = np.zeros(count, dtype=np.float32)
    notes = [261.63, 329.63, 392.00, 329.63, 293.66, 349.23, 440.00, 349.23]
    beat = 0.5
    for i, start in enumerate(np.arange(0, duration, beat)):
        freq = notes[i % len(notes)]
        a = int(start * sample_rate)
        n = min(int(beat * sample_rate), count-a)
        if n <= 0:
            continue
        t = np.arange(n, dtype=np.float32) / sample_rate
        envelope = np.minimum(1.0, t*12) * np.exp(-t*2.8)
        tone = np.sin(2*np.pi*freq*t) + 0.35*np.sin(2*np.pi*freq*2*t)
        audio[a:a+n] += 0.11 * tone * envelope
    audio = np.clip(audio, -0.95, 0.95)
    pcm = (audio * 32767).astype("<i2")
    with wave.open(output_path, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(sample_rate)
        out.writeframes(pcm.tobytes())

def mix_audio(video_path: str, voice_path: str | None, music_path: str, output_path: str, duration: int):
    cmd = ["ffmpeg", "-y", "-i", video_path]
    if voice_path:
        cmd += ["-i", voice_path]
    cmd += ["-i", music_path]
    if voice_path:
        filter_complex = "[1:a]volume=1.0[voice];[2:a]volume=0.12[music];[voice][music]amix=inputs=2:duration=longest:dropout_transition=1[a]"
        audio_map = "[a]"
    else:
        filter_complex = "[1:a]volume=0.18[a]"
        audio_map = "[a]"
    cmd += ["-filter_complex", filter_complex, "-map", "0:v:0", "-map", audio_map,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
            "-t", str(duration), "-movflags", "+faststart", output_path]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
