"""One run creates one episode; the workflow runs twice daily."""
import os
import json
import logging
from pathlib import Path
from datetime import datetime, timezone
from .story_generator import generate_story
from .video_editor import render_video
from .publisher import publish_both

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

DEMO_STORY = {
    "title": "Milo and Luna's Little Star",
    "description": "Milo and Luna discover how helping a friend can make a little day brighter.",
    "characters": ["milo", "luna"],
    "scenes": [
        {"narration":"One sunny morning, Milo and Luna found a tiny star-shaped flower.","visual":"Milo and Luna explore a sunny garden full of flowers.","mood":"curious"},
        {"narration":"The flower looked thirsty, so they searched for a little water.","visual":"The friends look for a watering can near a garden path.","mood":"helpful"},
        {"narration":"Luna carefully carried a small blue watering can.","visual":"Luna carries a small blue watering can while Milo points to the flower.","mood":"happy"},
        {"narration":"Together they gave the flower a gentle drink.","visual":"Milo and Luna water the little star-shaped flower together.","mood":"kind"},
        {"narration":"Soon, a bright new blossom opened toward the sunshine.","visual":"A bright star-shaped blossom opens in the warm sunlight.","mood":"delighted"},
        {"narration":"They smiled, knowing small acts of kindness can help wonderful things grow.","visual":"Milo and Luna smile beside the blooming flower in the garden.","mood":"joyful"}
    ]
}

def main():
    settings = json.loads(Path("config/settings.json").read_text(encoding="utf-8"))
    run_id = os.getenv("GITHUB_RUN_ID", "local")
    run_number = os.getenv("GITHUB_RUN_NUMBER", "1")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = f"output/episode_{run_number}_{stamp}"
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    if os.getenv("DEMO_MODE", "false").lower() == "true":
        story = DEMO_STORY
        logging.info("Demo mode: using a built-in sample story (no Gemini call).")
    else:
        story = generate_story(settings, f"{run_id}-{run_number}")

    Path(output_dir, "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
    video = render_video(story, output_dir, settings["duration_seconds"], settings["fps"])
    logging.info("Rendered: %s", video)

    results = publish_both(video, story)
    Path(output_dir, "publishing.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    logging.info("Publishing results: %s", results)
    if any(item.get("status") == "error" for item in results):
        raise RuntimeError("One or more platform uploads failed. See publishing.json in the workflow artifact.")

if __name__ == "__main__":
    main()
