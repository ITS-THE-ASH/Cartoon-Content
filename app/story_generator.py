"""Gemini story generation; no paid fallback."""
import json
import os
from google import genai
from google.genai import types

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

def generate_story(settings: dict, episode_id: str) -> dict:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it as a repository Actions secret.")
    client = genai.Client(api_key=key)
    prompt = f"""
Write one original, child-friendly short story for viewers aged 4-9.
Return ONLY valid JSON using this structure:
{{
 "title": "short title",
 "description": "one-sentence description",
 "scenes": [
   {{"narration":"one short spoken sentence","visual":"clear visual action and setting","mood":"happy"}}
 ]
}}
Produce exactly {settings['scenes']} scenes. Each scene should advance one coherent story.
Use only these two recurring original characters and keep their appearance unchanged:
{json.dumps(settings['recurring_characters'])}
Use the characters Milo and Luna. No copyrighted characters, existing franchises,
famous studio names, lyrics, or imitation of a named artist.
End with a kind, positive, age-appropriate resolution.
Avoid scary, violent, unsafe or dangerous imitable behaviour.
Make this episode different from previous stories. Unique episode identifier: {episode_id}.
"""
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.85,
            response_mime_type="application/json"
        )
    )
    story = json.loads((response.text or "").strip())
    scenes = story.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != settings["scenes"]:
        raise ValueError("Gemini returned the wrong number of scenes.")
    for scene in scenes:
        if not isinstance(scene.get("narration"), str) or not isinstance(scene.get("visual"), str):
            raise ValueError("Every scene needs narration and visual description.")
    story["characters"] = ["milo", "luna"]
    story["title"] = str(story.get("title", "A Little Adventure"))[:90]
    story["description"] = str(story.get("description", ""))[:400]
    return story
