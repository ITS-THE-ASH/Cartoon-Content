"""Natural neural narration with separate character voices and a safe fallback."""
import logging
import math
import os
import shutil
import subprocess
import wave
from functools import lru_cache

import numpy as np

log = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _kokoro():
    from kokoro_onnx import Kokoro

    model_path = os.getenv("KOKORO_MODEL_PATH", ".cache/kokoro/kokoro-v1.0.onnx")
    voices_path = os.getenv("KOKORO_VOICES_PATH", ".cache/kokoro/voices-v1.0.bin")
    if not os.path.isfile(model_path) or not os.path.isfile(voices_path):
        raise FileNotFoundError("Kokoro model/voice files are missing")
    log.info("Loading Kokoro neural TTS model")
    return Kokoro(model_path, voices_path)


def _synthesize(text: str, voice: str, speed: float = 1.0):
    samples, sample_rate = _kokoro().create(
        text, voice=voice, speed=speed, lang="en-us"
    )
    audio = np.asarray(samples, dtype=np.float32).reshape(-1)
    if audio.size == 0:
        raise RuntimeError("Kokoro returned empty audio")
    return audio, int(sample_rate)


def make_voice(text: str, output_path: str) -> bool:
    """Compatibility fallback for short single-voice narration."""
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe or not text.strip():
        return False
    subprocess.run(
        [exe, "-v", "en-us+f3", "-s", "145", "-w", output_path, text],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return True


def make_episode_voice(story: dict, output_path: str, target_scene_seconds: int = 8):
    """Build a paced episode track, alternating narrator and character voices."""
    scenes = story.get("scenes", [])
    if not scenes:
        raise ValueError("Story has no scenes")

    try:
        import soundfile as sf

        parts = []
        scene_durations = []
        sample_rate = None
        for index, scene in enumerate(scenes):
            segment = []
            narration = str(scene.get("narration", "")).strip()
            dialogue = str(scene.get("dialogue", "")).strip()
            if narration:
                audio, rate = _synthesize(narration, "bf_emma", 0.98)
                sample_rate = sample_rate or rate
                if rate != sample_rate:
                    raise RuntimeError("Kokoro returned inconsistent sample rates")
                segment.append(audio)
            if dialogue:
                segment.append(np.zeros(int(sample_rate * 0.28), dtype=np.float32))
                default_speaker = "milo" if index % 2 == 0 else "luna"
                speaker = str(scene.get("speaker", default_speaker)).lower()
                character_voice = "am_adam" if speaker == "milo" else "af_bella"
                audio, rate = _synthesize(dialogue, character_voice, 1.0)
                if rate != sample_rate:
                    raise RuntimeError("Kokoro returned inconsistent sample rates")
                segment.append(audio)
            if not segment:
                segment.append(np.zeros(int(1.0 * 24000), dtype=np.float32))
                sample_rate = sample_rate or 24000
            spoken = np.concatenate(segment)
            # Leave a little breathing room after each scene; never cut off speech.
            required = math.ceil(len(spoken) / sample_rate + 0.45)
            scene_seconds = max(int(target_scene_seconds), required)
            silence = np.zeros(max(0, scene_seconds * sample_rate - len(spoken)),
                               dtype=np.float32)
            parts.extend((spoken, silence))
            scene_durations.append(scene_seconds)

        full_audio = np.concatenate(parts)
        peak = float(np.max(np.abs(full_audio))) if full_audio.size else 0.0
        if peak > 0:
            full_audio = full_audio * min(0.92 / peak, 1.0)
        sf.write(output_path, full_audio, sample_rate, subtype="PCM_16")
        log.info("Kokoro generated %d seconds of paced narration", sum(scene_durations))
        return scene_durations
    except Exception:
        log.exception("Kokoro TTS failed; falling back to eSpeak")
        all_text = " ".join(
            " ".join(x for x in (s.get("narration", ""), s.get("dialogue", "")) if x)
            for s in scenes
        )
        if not make_voice(all_text, output_path):
            raise RuntimeError("Neither Kokoro nor eSpeak could create narration")
        # Ensure the visuals remain on screen long enough for fallback narration.
        try:
            import soundfile as sf
            info = sf.info(output_path)
            per_scene = max(int(target_scene_seconds),
                            math.ceil(info.duration / len(scenes)) + 1)
        except Exception:
            per_scene = max(int(target_scene_seconds), 10)
        return [per_scene] * len(scenes)


def make_music(output_path: str, duration: int, sample_rate: int = 22050):
    """Create a soft original marimba-and-pad style instrumental bed."""
    count = duration * sample_rate
    audio = np.zeros(count, dtype=np.float32)
    chords = [
        (130.81, 164.81, 196.00),
        (146.83, 174.61, 220.00),
        (110.00, 146.83, 174.61),
        (130.81, 164.81, 196.00),
    ]
    # Soft sustained harmony underneath the melody.
    t = np.arange(count, dtype=np.float32) / sample_rate
    for bar, start in enumerate(range(0, duration, 4)):
        end = min(count, (start + 4) * sample_rate)
        local_t = t[:end-start*sample_rate]
        envelope = np.minimum(1.0, local_t * 2.0) * np.minimum(
            1.0, np.maximum(0.0, (4.0-local_t)/0.8)
        )
        chord = chords[bar % len(chords)]
        pad = sum(np.sin(2*np.pi*f*local_t) for f in chord) / 3.0
        audio[start*sample_rate:end] += 0.025 * pad * envelope

    # A gentle pentatonic plucked melody with short natural decay.
    melody = [523.25, 587.33, 659.25, 783.99, 659.25, 587.33, 440.00, 523.25]
    beat = 0.75
    for i, start in enumerate(np.arange(0, duration, beat)):
        freq = melody[i % len(melody)]
        a = int(start * sample_rate)
        n = min(int(0.55 * sample_rate), count-a)
        if n <= 0:
            continue
        local_t = np.arange(n, dtype=np.float32) / sample_rate
        envelope = np.exp(-local_t * 5.5) * np.minimum(1.0, local_t * 35.0)
        tone = (np.sin(2*np.pi*freq*local_t)
                + 0.22*np.sin(2*np.pi*freq*2.01*local_t)
                + 0.08*np.sin(2*np.pi*freq*3.9*local_t))
        audio[a:a+n] += 0.055 * tone * envelope

    audio = np.clip(audio, -0.8, 0.8)
    pcm = (audio * 32767).astype("<i2")
    with wave.open(output_path, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(sample_rate)
        out.writeframes(pcm.tobytes())


def mix_audio(video_path: str, voice_path: str | None, music_path: str,
              output_path: str, duration: int):
    cmd = ["ffmpeg", "-y", "-i", video_path]
    if voice_path:
        cmd += ["-i", voice_path]
    cmd += ["-i", music_path]
    if voice_path:
        filter_complex = (
            "[1:a]volume=1.0[voice];"
            "[2:a]volume=0.055[music];"
            "[voice][music]amix=inputs=2:duration=longest:dropout_transition=1[a]"
        )
        audio_map = "[a]"
    else:
        filter_complex = "[1:a]volume=0.055[a]"
        audio_map = "[a]"
    cmd += [
        "-filter_complex", filter_complex, "-map", "0:v:0", "-map", audio_map,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-t", str(duration), "-movflags", "+faststart", output_path,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
